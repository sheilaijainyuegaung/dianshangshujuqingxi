<template>
  <div class="page-container">
    <el-card shadow="hover">
      <template #header>
        <div class="flex-between">
          <span>营销策略中心</span>
          <div>
            <el-button type="primary" @click="generateStrategies" :loading="generating">
              <el-icon><Refresh /></el-icon>
              生成策略
            </el-button>
            <el-button @click="exportData">导出</el-button>
          </div>
        </div>
      </template>

      <!-- 策略统计 -->
      <el-row :gutter="20" style="margin-bottom: 20px">
        <el-col :span="12">
          <div class="chart-container" ref="channelChartEl"></div>
        </el-col>
        <el-col :span="12">
          <div class="chart-container" ref="goalChartEl"></div>
        </el-col>
      </el-row>

      <!-- 分群策略摘要 -->
      <h4>分群策略摘要</h4>
      <el-row :gutter="20" style="margin-bottom: 20px">
        <el-col :span="8" v-for="summary in segmentSummaries" :key="summary.segment_name">
          <el-card shadow="hover">
            <template #header>
              <span>{{ summary.segment_name }}</span>
            </template>
            <el-descriptions :column="1" size="small">
              <el-descriptions-item label="策略数量">{{ summary.strategy_count }}</el-descriptions-item>
              <el-descriptions-item label="推荐渠道">{{ summary.top_channels?.join(', ') }}</el-descriptions-item>
              <el-descriptions-item label="运营目标">{{ summary.top_goals?.join(', ') }}</el-descriptions-item>
              <el-descriptions-item label="预期ROI">{{ summary.avg_expected_roi?.toFixed(2) }}</el-descriptions-item>
            </el-descriptions>
          </el-card>
        </el-col>
      </el-row>

      <!-- 策略列表 -->
      <h4>营销策略列表</h4>
      <div class="table-operations">
        <el-select v-model="segmentFilter" placeholder="分群" clearable @change="loadStrategies">
          <el-option v-for="s in segmentSummaries" :key="s.segment_name" :label="s.segment_name" :value="s.segment_name" />
        </el-select>
        <el-select v-model="channelFilter" placeholder="渠道" clearable @change="loadStrategies">
          <el-option label="APP推送" value="APP推送" />
          <el-option label="短信" value="短信" />
          <el-option label="邮件" value="邮件" />
          <el-option label="外呼" value="外呼" />
        </el-select>
        <el-select v-model="goalFilter" placeholder="运营目标" clearable @change="loadStrategies">
          <el-option label="拉新" value="拉新" />
          <el-option label="促活" value="促活" />
          <el-option label="转化" value="转化" />
          <el-option label="复购" value="复购" />
          <el-option label="留存" value="留存" />
        </el-select>
      </div>

      <el-table :data="strategies" v-loading="loading" stripe>
        <el-table-column prop="user_id" label="用户ID" width="80" />
        <el-table-column prop="username" label="用户名" width="100" />
        <el-table-column prop="segment_name" label="所属分群" width="130">
          <template #default="{ row }">
            <el-tag>{{ row.segment_name }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="rfm_level" label="RFM等级" width="120">
          <template #default="{ row }">
            <el-tag type="warning">{{ row.rfm_level }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="recommended_channel" label="推荐渠道" width="100">
          <template #default="{ row }">
            <el-tag type="success">{{ row.recommended_channel }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="recommended_time" label="推荐时间" width="120" />
        <el-table-column prop="recommended_category" label="推荐品类" width="100" />
        <el-table-column prop="operation_goal" label="运营目标" width="100">
          <template #default="{ row }">
            <el-tag type="info">{{ row.operation_goal }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="discount_strategy" label="优惠策略" />
        <el-table-column label="预期效果" width="180">
          <template #default="{ row }">
            <div>CTR: {{ ((row.expected_ctr || 0) * 100).toFixed(1) }}%</div>
            <div>CVR: {{ ((row.expected_cvr || 0) * 100).toFixed(1) }}%</div>
            <div>ROI: {{ (row.expected_roi || 0).toFixed(2) }}</div>
          </template>
        </el-table-column>
        <el-table-column prop="priority" label="优先级" width="80">
          <template #default="{ row }">
            <el-tag :type="getPriorityType(row.priority)">{{ row.priority }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="showDetail(row)">详情</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="page"
        :page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="loadStrategies"
      />
    </el-card>

    <!-- 策略详情弹窗 -->
    <el-dialog v-model="detailVisible" title="营销策略详情" width="600px">
      <div v-if="currentStrategy">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="用户ID">{{ currentStrategy.user_id }}</el-descriptions-item>
          <el-descriptions-item label="用户名">{{ currentStrategy.username }}</el-descriptions-item>
          <el-descriptions-item label="所属分群">{{ currentStrategy.segment_name }}</el-descriptions-item>
          <el-descriptions-item label="RFM等级">{{ currentStrategy.rfm_level }}</el-descriptions-item>
          <el-descriptions-item label="推荐渠道">{{ currentStrategy.recommended_channel }}</el-descriptions-item>
          <el-descriptions-item label="推荐时间">{{ currentStrategy.recommended_time }}</el-descriptions-item>
          <el-descriptions-item label="推荐品类">{{ currentStrategy.recommended_category }}</el-descriptions-item>
          <el-descriptions-item label="优惠类型">{{ currentStrategy.discount_type }}</el-descriptions-item>
          <el-descriptions-item label="运营目标">{{ currentStrategy.operation_goal }}</el-descriptions-item>
          <el-descriptions-item label="建议折扣">{{ (currentStrategy.suggested_discount * 100).toFixed(0) }}%</el-descriptions-item>
        </el-descriptions>

        <el-divider>策略说明</el-divider>
        <p>{{ currentStrategy.strategy_rationale }}</p>

        <el-divider>预期效果</el-divider>
        <el-row :gutter="20">
          <el-col :span="8">
            <div class="effect-item">
              <div class="effect-label">预期点击率</div>
              <div class="effect-value">{{ ((currentStrategy.expected_ctr || 0) * 100).toFixed(1) }}%</div>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="effect-item">
              <div class="effect-label">预期转化率</div>
              <div class="effect-value">{{ ((currentStrategy.expected_cvr || 0) * 100).toFixed(1) }}%</div>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="effect-item">
              <div class="effect-label">预期ROI</div>
              <div class="effect-value">{{ (currentStrategy.expected_roi || 0).toFixed(2) }}</div>
            </div>
          </el-col>
        </el-row>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { strategyAPI, exportAPI } from '@/api'
import { ElMessage } from 'element-plus'

const generating = ref(false)
const loading = ref(false)
const segmentSummaries = ref<any[]>([])
const strategies = ref<any[]>([])
const segmentFilter = ref('')
const channelFilter = ref('')
const goalFilter = ref('')
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)

let channelChart: echarts.ECharts | null = null
let goalChart: echarts.ECharts | null = null
const channelChartEl = ref<HTMLElement>()
const goalChartEl = ref<HTMLElement>()

const generateStrategies = async () => {
  generating.value = true
  try {
    const res = await strategyAPI.generateStrategies({})
    if (res.success) {
      ElMessage.success(res.message)
      loadSegmentSummaries()
      loadStrategies()
    }
  } finally {
    generating.value = false
  }
}

const loadSegmentSummaries = async () => {
  try {
    const res = await strategyAPI.getSegmentSummary()
    segmentSummaries.value = res.summaries || []
    updateCharts()
  } catch (error) {
    console.error('加载分群摘要失败:', error)
  }
}

const loadStrategies = async () => {
  loading.value = true
  try {
    const res = await strategyAPI.listStrategies({
      page: page.value,
      page_size: pageSize.value,
      segment_name: segmentFilter.value,
      channel: channelFilter.value,
      operation_goal: goalFilter.value
    })
    strategies.value = res.strategies || []
    total.value = res.total || 0
  } finally {
    loading.value = false
  }
}

const updateCharts = async () => {
  try {
    const [channelRes, goalRes] = await Promise.all([
      strategyAPI.getChannelDistribution(),
      strategyAPI.getGoalDistribution()
    ])

    if (channelChart && channelRes.success) {
      channelChart.setOption({
        tooltip: { trigger: 'item' },
        legend: { bottom: 0 },
        series: [{
          type: 'pie',
          radius: ['40%', '70%'],
          label: { show: true, formatter: '{b}: {c}人' },
          data: channelRes.distribution.labels?.map((name: string, i: number) => ({
            name,
            value: channelRes.distribution.values?.[i] || 0
          })) || []
        }]
      })
    }

    if (goalChart && goalRes.success) {
      goalChart.setOption({
        tooltip: { trigger: 'item' },
        legend: { bottom: 0 },
        series: [{
          type: 'pie',
          radius: '60%',
          label: { show: true, formatter: '{b}: {c}人' },
          data: goalRes.distribution.labels?.map((name: string, i: number) => ({
            name,
            value: goalRes.distribution.values?.[i] || 0
          })) || []
        }]
      })
    }
  } catch (error) {
    console.error('更新图表失败:', error)
  }
}

const detailVisible = ref(false)
const currentStrategy = ref<any>(null)

const showDetail = (row: any) => {
  currentStrategy.value = row
  detailVisible.value = true
}

const getPriorityType = (priority: number) => {
  const map: Record<number, string> = { 1: 'danger', 2: 'warning', 3: 'info', 4: '', 5: 'success' }
  return map[priority] || 'info'
}

const exportData = () => {
  exportAPI.exportStrategies()
}

onMounted(async () => {
  loadSegmentSummaries()
  loadStrategies()

  await nextTick()
  channelChart = echarts.init(channelChartEl.value!)
  goalChart = echarts.init(goalChartEl.value!)
  window.addEventListener('resize', () => {
    channelChart?.resize()
    goalChart?.resize()
  })
})
</script>

<style scoped>
.effect-item {
  text-align: center;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 4px;
}

.effect-label {
  font-size: 14px;
  color: #909399;
}

.effect-value {
  font-size: 20px;
  font-weight: bold;
  color: #409eff;
  margin-top: 8px;
}

.chart-container {
  height: 300px;
}
</style>
