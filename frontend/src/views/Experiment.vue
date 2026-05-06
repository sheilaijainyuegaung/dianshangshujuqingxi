<template>
  <div class="page-container">
    <el-card shadow="hover">
      <template #header>
        <div class="flex-between">
          <span>A/B实验分析</span>
          <el-button type="primary" @click="initDemo" :loading="initializing">
            <el-icon><Refresh /></el-icon>
            加载演示数据
          </el-button>
        </div>
      </template>

      <!-- 实验列表 -->
      <el-table :data="experiments" v-loading="loading" stripe>
        <el-table-column prop="experiment_id" label="ID" width="60" />
        <el-table-column prop="experiment_name" label="实验名称" width="200" />
        <el-table-column label="分组" width="200">
          <template #default="{ row }">
            A: {{ row.group_a_name }} vs B: {{ row.group_b_name }}
          </template>
        </el-table-column>
        <el-table-column label="样本量" width="120">
          <template #default="{ row }">
            {{ row.group_a_size }} / {{ row.group_b_size }}
          </template>
        </el-table-column>
        <el-table-column label="B组CVR提升" width="120">
          <template #default="{ row }">
            <span :style="{ color: row.uplift_cvr > 0 ? '#67c23a' : '#f56c6c' }">
              {{ (row.uplift_cvr * 100).toFixed(2) }}%
            </span>
          </template>
        </el-table-column>
        <el-table-column label="B组ROI提升" width="120">
          <template #default="{ row }">
            <span :style="{ color: row.uplift_roi > 0 ? '#67c23a' : '#f56c6c' }">
              +{{ row.uplift_roi?.toFixed(2) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="统计显著性" width="100">
          <template #default="{ row }">
            <el-tag :type="row.is_significant ? 'success' : 'info'">
              {{ row.is_significant ? '显著' : '不显著' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'running' ? 'primary' : 'success'">
              {{ row.status === 'running' ? '进行中' : '已完成' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="showDetail(row)">详情</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 实验详情弹窗 -->
    <el-dialog v-model="detailVisible" title="实验详情" width="900px">
      <div v-if="currentExperiment">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="实验名称" :span="2">{{ currentExperiment.experiment_name }}</el-descriptions-item>
          <el-descriptions-item label="A组">{{ currentExperiment.group_a_name }}</el-descriptions-item>
          <el-descriptions-item label="B组">{{ currentExperiment.group_b_name }}</el-descriptions-item>
          <el-descriptions-item label="A组样本">{{ currentExperiment.group_a_size }}</el-descriptions-item>
          <el-descriptions-item label="B组样本">{{ currentExperiment.group_b_size }}</el-descriptions-item>
          <el-descriptions-item label="P值">{{ currentExperiment.p_value }}</el-descriptions-item>
          <el-descriptions-item label="置信度">{{ (currentExperiment.confidence_level * 100).toFixed(0) }}%</el-descriptions-item>
        </el-descriptions>

        <!-- 效果对比图 -->
        <el-divider>效果对比</el-divider>
        <div class="comparison-chart" ref="comparisonChartEl"></div>

        <!-- 详细数据 -->
        <el-divider>详细数据</el-divider>
        <el-table :data="comparisonData" size="small">
          <el-table-column prop="metric" label="指标" width="120" />
          <el-table-column prop="group_a" label="A组" width="120">
            <template #default="{ row }">{{ formatValue(row.group_a, row.type) }}</template>
          </el-table-column>
          <el-table-column prop="group_b" label="B组" width="120">
            <template #default="{ row }">{{ formatValue(row.group_b, row.type) }}</template>
          </el-table-column>
          <el-table-column prop="uplift" label="增量">
            <template #default="{ row }">
              <span :style="{ color: row.uplift > 0 ? '#67c23a' : '#f56c6c' }">
                {{ row.uplift > 0 ? '+' : '' }}{{ formatValue(row.uplift, row.type) }}
              </span>
            </template>
          </el-table-column>
        </el-table>

        <!-- 结论 -->
        <el-divider>实验结论</el-divider>
        <el-alert :title="currentExperiment.conclusion" type="success" :closable="false" />
        <el-alert :title="currentExperiment.recommendation" type="warning" :closable="false" style="margin-top: 10px" />
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { experimentAPI } from '@/api'
import { ElMessage } from 'element-plus'

const loading = ref(false)
const initializing = ref(false)
const experiments = ref<any[]>([])
const detailVisible = ref(false)
const currentExperiment = ref<any>(null)

let comparisonChart: echarts.ECharts | null = null
const comparisonChartEl = ref<HTMLElement>()

const loadExperiments = async () => {
  loading.value = true
  try {
    const res = await experimentAPI.listExperiments({ page: 1, page_size: 100 })
    experiments.value = res.experiments || []
  } finally {
    loading.value = false
  }
}

const initDemo = async () => {
  initializing.value = true
  try {
    await experimentAPI.initDemoExperiments()
    ElMessage.success('演示数据加载成功')
    loadExperiments()
  } finally {
    initializing.value = false
  }
}

const showDetail = async (row: any) => {
  currentExperiment.value = row
  detailVisible.value = true

  await nextTick()
  updateComparisonChart(row)
}

const comparisonData = ref<any[]>([])

const updateComparisonChart = (exp: any) => {
  if (!comparisonChart) {
    comparisonChart = echarts.init(comparisonChartEl.value!)
  }

  comparisonData.value = [
    { metric: 'CTR', group_a: exp.group_a_ctr * 100, group_b: exp.group_b_ctr * 100, uplift: exp.uplift_ctr * 100, type: 'percent' },
    { metric: 'CVR', group_a: exp.group_a_cvr * 100, group_b: exp.group_b_cvr * 100, uplift: exp.uplift_cvr * 100, type: 'percent' },
    { metric: '复购率', group_a: exp.group_a_repurchase_rate * 100, group_b: exp.group_b_repurchase_rate * 100, uplift: exp.uplift_repurchase * 100, type: 'percent' },
    { metric: 'ROI', group_a: exp.group_a_roi, group_b: exp.group_b_roi, uplift: exp.uplift_roi, type: 'number' },
    { metric: '客单价', group_a: exp.group_a_avg_order_amount, group_b: exp.group_b_avg_order_amount, uplift: 0, type: 'money' }
  ]

  comparisonChart.setOption({
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    legend: { data: ['A组', 'B组', '增量'] },
    xAxis: { type: 'category', data: comparisonData.value.map(d => d.metric) },
    yAxis: [
      { type: 'value', name: 'A组/B组', position: 'left' },
      { type: 'value', name: '增量', position: 'right' }
    ],
    series: [
      { name: 'A组', type: 'bar', data: comparisonData.value.map(d => d.group_a), itemStyle: { color: '#909399' } },
      { name: 'B组', type: 'bar', data: comparisonData.value.map(d => d.group_b), itemStyle: { color: '#409eff' } },
      { name: '增量', type: 'line', yAxisIndex: 1, data: comparisonData.value.map(d => d.uplift), itemStyle: { color: '#67c23a' } }
    ]
  })
}

const formatValue = (val: number, type: string) => {
  if (type === 'percent') return val.toFixed(2) + '%'
  if (type === 'money') return '¥' + val.toFixed(2)
  return val.toFixed(2)
}

onMounted(() => {
  loadExperiments()
})
</script>

<style scoped>
.comparison-chart {
  height: 300px;
}
</style>
