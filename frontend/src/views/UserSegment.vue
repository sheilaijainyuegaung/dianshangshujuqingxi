<template>
  <div class="page-container">
    <el-card shadow="hover">
      <template #header>
        <div class="flex-between">
          <span>用户分群（KMeans聚类）</span>
          <div>
            <el-input-number v-model="clusterConfig.nClusters" :min="3" :max="8" label="聚类数量" />
            <el-button type="primary" @click="performClustering" :loading="clustering">
              <el-icon><Refresh /></el-icon>
              执行聚类
            </el-button>
            <el-button @click="exportData">导出</el-button>
          </div>
        </div>
      </template>

      <!-- 分群统计 -->
      <el-row :gutter="20" style="margin-bottom: 20px">
        <el-col :span="12">
          <div class="chart-container" ref="segmentChartEl"></div>
        </el-col>
        <el-col :span="12">
          <div class="chart-container" ref="radarChartEl"></div>
        </el-col>
      </el-row>

      <!-- 分群表格 -->
      <el-table :data="segmentStats" stripe>
        <el-table-column prop="segment_name" label="分群名称" width="150" />
        <el-table-column prop="user_count" label="用户数" width="100" sortable />
        <el-table-column prop="percentage" label="占比" width="80">
          <template #default="{ row }">{{ row.percentage }}%</template>
        </el-table-column>
        <el-table-column prop="segment_description" label="分群描述" />
        <el-table-column prop="avg_order_amount" label="平均客单价" width="120">
          <template #default="{ row }">¥{{ row.avg_order_amount?.toFixed(2) }}</template>
        </el-table-column>
        <el-table-column prop="avg_order_frequency" label="平均频率" width="100" />
        <el-table-column prop="avg_activity_score" label="活跃度得分" width="120" />
      </el-table>

      <el-divider />

      <!-- 用户分群列表 -->
      <h4>分群用户列表</h4>
      <div class="table-operations">
        <el-select v-model="segmentFilter" placeholder="选择分群" clearable @change="loadSegmentUsers">
          <el-option v-for="s in segmentStats" :key="s.segment_name" :label="s.segment_name" :value="s.segment_name" />
        </el-select>
      </div>

      <el-table :data="segmentUsers" v-loading="loading" stripe>
        <el-table-column prop="user_id" label="用户ID" width="80" />
        <el-table-column prop="username" label="用户名" width="100" />
        <el-table-column prop="segment_name" label="所属分群" width="150">
          <template #default="{ row }">
            <el-tag>{{ row.segment_name }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="avg_order_amount" label="平均客单价" width="120">
          <template #default="{ row }">¥{{ row.avg_order_amount?.toFixed(2) }}</template>
        </el-table-column>
        <el-table-column prop="order_frequency" label="下单频率" width="100" />
        <el-table-column prop="activity_score" label="活跃度" width="100" />
        <el-table-column prop="category_diversity" label="品类多样性" width="100" />
      </el-table>

      <el-pagination
        v-model:current-page="page"
        :page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="loadSegmentUsers"
      />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { segmentAPI, exportAPI } from '@/api'
import { ElMessage } from 'element-plus'

const clusterConfig = ref({ nClusters: 5 })
const clustering = ref(false)
const loading = ref(false)
const segmentStats = ref<any[]>([])
const segmentUsers = ref<any[]>([])
const segmentFilter = ref('')
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)

let segmentChart: echarts.ECharts | null = null
let radarChart: echarts.ECharts | null = null
const segmentChartEl = ref<HTMLElement>()
const radarChartEl = ref<HTMLElement>()

const performClustering = async () => {
  clustering.value = true
  try {
    const res = await segmentAPI.performClustering(clusterConfig.value.nClusters)
    if (res.success) {
      ElMessage.success(res.message)
      loadSegmentStats()
      loadSegmentUsers()
    }
  } finally {
    clustering.value = false
  }
}

const loadSegmentStats = async () => {
  try {
    const res = await segmentAPI.getSegmentStats()
    segmentStats.value = res.segment_stats || []
    total.value = res.total_users || 0
    updateCharts()
  } catch (error) {
    console.error('加载分群统计失败:', error)
  }
}

const loadSegmentUsers = async () => {
  loading.value = true
  try {
    const res = await segmentAPI.listSegments({
      page: page.value,
      page_size: pageSize.value,
      segment_name: segmentFilter.value
    })
    segmentUsers.value = res.segments || []
    total.value = res.total || 0
  } finally {
    loading.value = false
  }
}

const updateCharts = () => {
  if (segmentStats.value.length === 0) return

  // 柱状图
  if (segmentChart) {
    segmentChart.setOption({
      tooltip: { trigger: 'axis' },
      xAxis: { type: 'category', data: segmentStats.value.map(s => s.segment_name) },
      yAxis: { type: 'value', name: '用户数' },
      series: [{
        type: 'bar',
        data: segmentStats.value.map(s => s.user_count),
        itemStyle: { color: '#409eff', borderRadius: [4, 4, 0, 0] },
        label: { show: true, position: 'top' }
      }]
    })
  }

  // 雷达图（第一个分群的特征）
  if (radarChart && segmentStats.value.length > 0) {
    const first = segmentStats.value[0]
    radarChart.setOption({
      tooltip: {},
      radar: {
        indicator: [
          { name: '客单价', max: 100 },
          { name: '消费频率', max: 100 },
          { name: '活跃度', max: 100 },
          { name: '品类多样性', max: 100 },
          { name: '价格敏感度', max: 100 }
        ]
      },
      series: [{
        type: 'radar',
        data: [{
          value: [
            Math.min(first.avg_order_amount / 10, 100),
            Math.min(first.avg_order_frequency * 10, 100),
            Math.min(first.avg_activity_score / 5, 100),
            Math.min(first.avg_category_diversity * 100, 100),
            Math.min(first.avg_price_sensitivity * 100, 100)
          ],
          name: first.segment_name
        }]
      }]
    })
  }
}

const exportData = () => {
  exportAPI.exportSegments()
}

onMounted(async () => {
  loadSegmentStats()
  loadSegmentUsers()

  await nextTick()
  segmentChart = echarts.init(segmentChartEl.value!)
  radarChart = echarts.init(radarChartEl.value!)
  window.addEventListener('resize', () => {
    segmentChart?.resize()
    radarChart?.resize()
  })
})
</script>

<style scoped>
.chart-container {
  height: 300px;
}
</style>
