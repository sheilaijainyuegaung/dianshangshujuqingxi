<template>
  <div class="dashboard">
    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stat-row">
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-icon" style="background: #409eff">
              <el-icon><User /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.total_users || 0 }}</div>
              <div class="stat-label">用户总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-icon" style="background: #67c23a">
              <el-icon><ShoppingCart /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.total_orders || 0 }}</div>
              <div class="stat-label">订单总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-icon" style="background: #e6a23c">
              <el-icon><Goods /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.total_products || 0 }}</div>
              <div class="stat-label">商品总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-icon" style="background: #f56c6c">
              <el-icon><Money /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">¥{{ formatNumber(stats.total_revenue) }}</div>
              <div class="stat-label">总收入</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 关键指标 -->
    <el-row :gutter="20" class="stat-row">
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-value" style="color: #67c23a">{{ formatPercent(stats.repurchase_rate) }}</div>
            <div class="stat-label">复购率</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-value" style="color: #409eff">¥{{ formatNumber(stats.avg_order_amount) }}</div>
            <div class="stat-label">平均客单价</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-value" style="color: #e6a23c">{{ formatPercent(stats.conversion_rate) }}</div>
            <div class="stat-label">转化率</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-value" style="color: #f56c6c">{{ stats.active_users || 0 }}</div>
            <div class="stat-label">活跃用户数</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表区域 -->
    <el-row :gutter="20" class="chart-row">
      <el-col :span="16">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>订单趋势</span>
              <el-radio-group v-model="trendDays" size="small" @change="loadTrends">
                <el-radio-button :value="7">近7天</el-radio-button>
                <el-radio-button :value="14">近14天</el-radio-button>
                <el-radio-button :value="30">近30天</el-radio-button>
              </el-radio-group>
            </div>
          </template>
          <div class="chart-container" ref="orderTrendChartEl"></div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>
            <span>用户等级分布</span>
          </template>
          <div class="chart-container" ref="userLevelChartEl"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 分布图表 -->
    <el-row :gutter="20" class="chart-row">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <span>RFM用户分层</span>
          </template>
          <div class="chart-container" ref="rfmDistChartEl"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <span>用户分群分布</span>
          </template>
          <div class="chart-container" ref="segmentDistChartEl"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 热销商品和近期订单 -->
    <el-row :gutter="20" class="chart-row">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <span>热销商品TOP10</span>
          </template>
          <el-table :data="topProducts" style="width: 100%">
            <el-table-column prop="product_name" label="商品名称" />
            <el-table-column prop="category" label="品类" width="100" />
            <el-table-column prop="sales_count" label="销量" width="100" sortable />
            <el-table-column prop="price" label="价格" width="100">
              <template #default="{ row }">¥{{ row.price }}</template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <span>近期订单</span>
          </template>
          <el-table :data="recentOrders" style="width: 100%">
            <el-table-column prop="order_no" label="订单号" width="160" />
            <el-table-column prop="username" label="用户名" width="100" />
            <el-table-column prop="actual_amount" label="金额" width="100">
              <template #default="{ row }">¥{{ row.actual_amount }}</template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="getStatusType(row.status)">{{ getStatusText(row.status) }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="order_time" label="时间" width="160">
              <template #default="{ row }">{{ formatTime(row.order_time) }}</template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { dashboardAPI } from '@/api'

// 数据
const stats = ref<any>({})
const orderTrend = ref<any[]>([])
const activeTrend = ref<any[]>([])
const rfmDist = ref<any>({})
const segmentDist = ref<any>({})
const userLevelDist = ref<any>({})
const topProducts = ref<any[]>([])
const recentOrders = ref<any[]>([])
const trendDays = ref(30)

// 图表实例
let orderTrendChart: echarts.ECharts | null = null
let userLevelChart: echarts.ECharts | null = null
let rfmDistChart: echarts.ECharts | null = null
let segmentDistChart: echarts.ECharts | null = null

// 加载统计数据
const loadStats = async () => {
  try {
    const res = await dashboardAPI.getStats()
    stats.value = res
  } catch (error) {
    console.error('加载统计失败:', error)
  }
}

// 加载趋势数据
const loadTrends = async () => {
  try {
    const res = await dashboardAPI.getTrends(trendDays.value)
    orderTrend.value = res.order_trend || []
    activeTrend.value = res.active_trend || []
    updateOrderTrendChart()
  } catch (error) {
    console.error('加载趋势失败:', error)
  }
}

// 加载分布数据
const loadDistributions = async () => {
  try {
    const res = await dashboardAPI.getDistributions()
    rfmDist.value = res.rfm_distribution || {}
    segmentDist.value = res.segment_distribution || {}
    userLevelDist.value = res.user_level_distribution || {}
    updateRFMChart()
    updateSegmentChart()
    updateUserLevelChart()
  } catch (error) {
    console.error('加载分布失败:', error)
  }
}

// 加载热销商品
const loadTopProducts = async () => {
  try {
    const res = await dashboardAPI.getTopProducts(10)
    topProducts.value = res || []
  } catch (error) {
    console.error('加载热销商品失败:', error)
  }
}

// 加载近期订单
const loadRecentOrders = async () => {
  try {
    const res = await dashboardAPI.getRecentOrders(10)
    recentOrders.value = res || []
  } catch (error) {
    console.error('加载近期订单失败:', error)
  }
}

// 更新订单趋势图
const updateOrderTrendChart = () => {
  if (!orderTrendChart) return
  const dates = orderTrend.value.map((item: any) => item.date)
  const amounts = orderTrend.value.map((item: any) => item.order_amount)
  const maxAmount = Math.max(...amounts)
  const interval = Math.ceil(maxAmount / 4)

  orderTrendChart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: 70, right: 30, top: 40, bottom: 50 },
    xAxis: {
      type: 'category',
      data: dates,
      boundaryGap: false,
      axisLabel: { interval: Math.floor(dates.length / 7), rotate: 0 }
    },
    yAxis: {
      type: 'value',
      name: '销售额',
      min: 0,
      max: Math.ceil(maxAmount / 10000) * 10000 + 10000,
      interval: interval * 2,
      splitLine: { lineStyle: { type: 'dashed', width: 1 } },
      axisLabel: { formatter: (val: number) => val >= 10000 ? (val/10000).toFixed(1) + '万' : val }
    },
    series: [{
      name: '销售额',
      type: 'line',
      smooth: 0.3,
      data: amounts,
      areaStyle: { color: 'rgba(64, 158, 255, 0.2)' },
      itemStyle: { color: '#409eff' },
      lineStyle: { width: 2 }
    }]
  }, { notMerge: true })
}

// 更新RFM分布图
const updateRFMChart = () => {
  if (!rfmDistChart) return
  rfmDistChart.setOption({
    tooltip: { trigger: 'item' },
    legend: { bottom: 0, type: 'scroll' },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      center: ['50%', '45%'],
      avoidLabelOverlap: false,
      itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
      label: { show: true, formatter: '{b}: {c}人' },
      data: rfmDist.value.labels?.map((label: string, i: number) => ({
        name: label,
        value: rfmDist.value.values?.[i] || 0
      })) || []
    }]
  }, { notMerge: true })
}

// 更新分群分布图
const updateSegmentChart = () => {
  if (!segmentDistChart) return
  const labels = segmentDist.value.labels || []
  const values = segmentDist.value.values || []
  const maxVal = Math.max(...values)
  const interval = Math.ceil(maxVal / 4)

  segmentDistChart.setOption({
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: 70, right: 30, top: 40, bottom: 80 },
    xAxis: {
      type: 'category',
      data: labels,
      axisLabel: { interval: 0, rotate: 15 }
    },
    yAxis: {
      type: 'value',
      name: '用户数',
      min: 0,
      max: Math.ceil(maxVal / 100) * 100 + 50,
      interval: interval,
      splitLine: { lineStyle: { type: 'dashed', width: 1 } }
    },
    series: [{
      type: 'bar',
      data: values,
      itemStyle: { color: '#67c23a', borderRadius: [4, 4, 0, 0] },
      barWidth: '50%'
    }]
  }, { notMerge: true })
}

// 更新用户等级图
const updateUserLevelChart = () => {
  if (!userLevelChart) return
  userLevelChart.setOption({
    tooltip: { trigger: 'item' },
    legend: { bottom: 0, type: 'scroll' },
    series: [{
      type: 'pie',
      radius: '55%',
      center: ['50%', '45%'],
      label: { show: true, formatter: '{b}: {c}人' },
      data: userLevelDist.value.labels?.map((label: string, i: number) => ({
        name: label,
        value: userLevelDist.value.values?.[i] || 0
      })) || []
    }]
  }, { notMerge: true })
}

// 初始化图表
const initCharts = () => {
  orderTrendChart = echarts.init(orderTrendChartEl.value!)
  userLevelChart = echarts.init(userLevelChartEl.value!)
  rfmDistChart = echarts.init(rfmDistChartEl.value!)
  segmentDistChart = echarts.init(segmentDistChartEl.value!)
}

const orderTrendChartEl = ref<HTMLElement | undefined>(undefined)
const userLevelChartEl = ref<HTMLElement | undefined>(undefined)
const rfmDistChartEl = ref<HTMLElement | undefined>(undefined)
const segmentDistChartEl = ref<HTMLElement | undefined>(undefined)

// 工具函数
const formatNumber = (num: number) => {
  if (!num) return '0'
  if (num >= 10000) return (num / 10000).toFixed(1) + '万'
  return num.toFixed(2)
}

const formatPercent = (num: number) => {
  if (!num) return '0%'
  return (num * 100).toFixed(2) + '%'
}

const formatTime = (time: string) => {
  if (!time) return '-'
  return new Date(time).toLocaleString('zh-CN')
}

const getStatusType = (status: string) => {
  const map: Record<string, string> = {
    pending: 'warning',
    paid: 'success',
    shipped: 'primary',
    delivered: 'info',
    cancelled: 'danger'
  }
  return map[status] || 'info'
}

const getStatusText = (status: string) => {
  const map: Record<string, string> = {
    pending: '待支付',
    paid: '已支付',
    shipped: '已发货',
    delivered: '已完成',
    cancelled: '已取消'
  }
  return map[status] || status
}

// 挂载时加载数据
onMounted(async () => {
  // 先初始化图表
  await nextTick()
  initCharts()

  // 再加载数据
  await loadStats()
  await loadTrends()
  await loadDistributions()
  await loadTopProducts()
  await loadRecentOrders()

  // 图表数据更新
  updateOrderTrendChart()
  updateRFMChart()
  updateSegmentChart()
  updateUserLevelChart()

  window.addEventListener('resize', () => {
    orderTrendChart?.resize()
    userLevelChart?.resize()
    rfmDistChart?.resize()
    segmentDistChart?.resize()
  })
})
</script>

<style scoped>
.dashboard {
  width: 100%;
}

.stat-row {
  margin-bottom: 20px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 16px;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 28px;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 4px;
}

.chart-row {
  margin-bottom: 20px;
}

.chart-container {
  height: 300px;
  width: 100%;
  position: relative;
}
</style>
