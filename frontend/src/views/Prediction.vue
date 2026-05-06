<template>
  <div class="page-container">
    <el-card shadow="hover">
      <template #header>
        <div class="flex-between">
          <span>消费倾向预测（LSTM模型）</span>
          <div>
            <el-button type="primary" @click="trainModel" :loading="training">
              <el-icon><Refresh /></el-icon>
              训练模型
            </el-button>
            <el-button type="success" @click="makePredictions" :loading="predicting">
              <el-icon><MagicStick /></el-icon>
              执行预测
            </el-button>
          </div>
        </div>
      </template>

      <!-- 模型信息 -->
      <el-alert v-if="modelInfo" :title="`模型训练完成: ${modelInfo.model_name} ${modelInfo.model_version}`" type="success" :closable="false" style="margin-bottom: 20px">
        <template #default>
          <p>训练样本: {{ modelInfo.train_samples }} | 测试样本: {{ modelInfo.test_samples }}</p>
          <p>准确率: {{ ((modelInfo.accuracy || 0) * 100).toFixed(2) }}% | Loss: {{ (modelInfo.loss || 0).toFixed(4) }}</p>
        </template>
      </el-alert>

      <!-- 预测统计 -->
      <el-row :gutter="20" style="margin-bottom: 20px">
        <el-col :span="12">
          <div class="chart-container" ref="probChartEl"></div>
        </el-col>
        <el-col :span="12">
          <div class="chart-container" ref="churnChartEl"></div>
        </el-col>
      </el-row>

      <!-- 高潜力用户 -->
      <h4>高购买意向用户TOP20</h4>
      <el-table :data="highPotentialUsers" stripe>
        <el-table-column type="index" label="排名" width="60" />
        <el-table-column prop="user_id" label="用户ID" width="80" />
        <el-table-column prop="username" label="用户名" width="100" />
        <el-table-column prop="purchase_probability" label="购买概率" width="120">
          <template #default="{ row }">
            <el-progress :percentage="(row.purchase_probability * 100).toFixed(1)" :color="getProbabilityColor(row.purchase_probability)" />
          </template>
        </el-table-column>
        <el-table-column prop="predicted_category" label="预测品类" width="100" />
        <el-table-column prop="activation_suggestion" label="建议促活" width="100">
          <template #default="{ row }">
            <el-tag :type="row.activation_suggestion === '是' ? 'danger' : 'success'">{{ row.activation_suggestion }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="churn_risk" label="流失风险" width="100">
          <template #default="{ row }">
            <el-tag :type="getChurnType(row.churn_risk)">{{ row.churn_risk }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="prediction_explanation" label="预测解释" />
      </el-table>

      <el-divider />

      <!-- 全部预测结果 -->
      <h4>预测结果列表</h4>
      <div class="table-operations">
        <el-select v-model="churnFilter" placeholder="流失风险" clearable @change="loadPredictions">
          <el-option label="高" value="高" />
          <el-option label="中" value="中" />
          <el-option label="低" value="低" />
        </el-select>
      </div>

      <el-table :data="predictions" v-loading="loading" stripe>
        <el-table-column prop="user_id" label="用户ID" width="80" />
        <el-table-column prop="username" label="用户名" width="100" />
        <el-table-column prop="purchase_probability" label="购买概率" width="120">
          <template #default="{ row }">
            <span :style="{ color: getProbabilityColor(row.purchase_probability) }">
              {{ (row.purchase_probability * 100).toFixed(1) }}%
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="repurchase_probability" label="复购概率" width="120">
          <template #default="{ row }">{{ (row.repurchase_probability * 100).toFixed(1) }}%</template>
        </el-table-column>
        <el-table-column prop="predicted_category" label="预测品类" width="100" />
        <el-table-column prop="activation_suggestion" label="建议促活" width="100">
          <template #default="{ row }">
            <el-tag :type="row.activation_suggestion === '是' ? 'danger' : 'success'">{{ row.activation_suggestion }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="churn_risk" label="流失风险" width="100">
          <template #default="{ row }">
            <el-tag :type="getChurnType(row.churn_risk)">{{ row.churn_risk }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="confidence" label="置信度" width="80">
          <template #default="{ row }">{{ (row.confidence * 100).toFixed(0) }}%</template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="page"
        :page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="loadPredictions"
      />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { predictionAPI } from '@/api'
import { ElMessage } from 'element-plus'

const training = ref(false)
const predicting = ref(false)
const loading = ref(false)
const modelInfo = ref<any>(null)
const highPotentialUsers = ref<any[]>([])
const predictions = ref<any[]>([])
const churnFilter = ref('')
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)

let probChart: echarts.ECharts | null = null
let churnChart: echarts.ECharts | null = null
const probChartEl = ref<HTMLElement>()
const churnChartEl = ref<HTMLElement>()

const trainModel = async () => {
  training.value = true
  try {
    const res = await predictionAPI.trainModel({ epochs: 10, batch_size: 32 })
    if (res.success) {
      modelInfo.value = res.model_info
      ElMessage.success('模型训练完成')
    }
  } finally {
    training.value = false
  }
}

const makePredictions = async () => {
  predicting.value = true
  try {
    const res = await predictionAPI.makePredictions()
    if (res.success) {
      ElMessage.success(res.message)
      loadHighPotentialUsers()
      loadPredictions()
      loadStats()
    }
  } finally {
    predicting.value = false
  }
}

const loadHighPotentialUsers = async () => {
  try {
    const res = await predictionAPI.getHighPotentialUsers(20)
    highPotentialUsers.value = res.high_potential_users || []
  } catch (error) {
    console.error('加载高潜力用户失败:', error)
  }
}

const loadPredictions = async () => {
  loading.value = true
  try {
    const res = await predictionAPI.listPredictions({
      page: page.value,
      page_size: pageSize.value,
      churn_risk: churnFilter.value
    })
    predictions.value = res.predictions || []
    total.value = res.total || 0
  } finally {
    loading.value = false
  }
}

const loadStats = async () => {
  try {
    const res = await predictionAPI.getPredictionStats()
    if (res.success) {
      updateCharts(res)
    }
  } catch (error) {
    console.error('加载统计失败:', error)
  }
}

const updateCharts = (stats: any) => {
  // 购买概率分布
  if (probChart && stats.probability_distribution) {
    probChart.setOption({
      tooltip: { trigger: 'axis' },
      xAxis: { type: 'category', data: stats.probability_distribution.map((p: any) => p.label) },
      yAxis: { type: 'value', name: '用户数' },
      series: [{
        type: 'bar',
        data: stats.probability_distribution.map((p: any) => p.count),
        itemStyle: { color: '#409eff', borderRadius: [4, 4, 0, 0] }
      }]
    })
  }

  // 流失风险分布
  if (churnChart && stats.churn_distribution) {
    churnChart.setOption({
      tooltip: { trigger: 'item' },
      legend: { bottom: 0 },
      series: [{
        type: 'pie',
        radius: '60%',
        label: { show: true, formatter: '{b}: {c}人' },
        data: stats.churn_distribution.labels?.map((name: string, i: number) => ({
          name,
          value: stats.churn_distribution.values?.[i] || 0
        })) || []
      }]
    })
  }
}

const getProbabilityColor = (prob: number) => {
  if (prob >= 0.6) return '#67c23a'
  if (prob >= 0.3) return '#e6a23c'
  return '#f56c6c'
}

const getChurnType = (risk: string) => {
  const map: Record<string, string> = { '高': 'danger', '中': 'warning', '低': 'success' }
  return map[risk] || 'info'
}

onMounted(async () => {
  loadHighPotentialUsers()
  loadPredictions()
  loadStats()

  await nextTick()
  probChart = echarts.init(probChartEl.value!)
  churnChart = echarts.init(churnChartEl.value!)
  window.addEventListener('resize', () => {
    probChart?.resize()
    churnChart?.resize()
  })
})
</script>

<style scoped>
.chart-container {
  height: 300px;
}
</style>
