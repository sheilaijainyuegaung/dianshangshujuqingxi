<template>
  <div class="visualization-container">
    <!-- 顶部标题 -->
    <div class="header">
      <h1>电商用户画像与营销策略数据大屏</h1>
      <div class="header-time">{{ currentTime }}</div>
    </div>

    <!-- 主要内容 -->
    <div class="content">
      <!-- 左侧 -->
      <div class="left-panel">
        <!-- 用户统计 -->
        <div class="panel-card">
          <div class="panel-title">用户统计</div>
          <div class="stat-grid">
            <div class="stat-box">
              <div class="stat-value">{{ stats.total_users || 0 }}</div>
              <div class="stat-label">用户总数</div>
            </div>
            <div class="stat-box">
              <div class="stat-value">{{ stats.active_users || 0 }}</div>
              <div class="stat-label">活跃用户</div>
            </div>
            <div class="stat-box">
              <div class="stat-value">{{ stats.total_orders || 0 }}</div>
              <div class="stat-label">订单总数</div>
            </div>
            <div class="stat-box">
              <div class="stat-value">¥{{ formatNumber(stats.total_revenue) }}</div>
              <div class="stat-label">总收入</div>
            </div>
          </div>
        </div>

        <!-- RFM分布 -->
        <div class="panel-card">
          <div class="panel-title">RFM用户分层</div>
          <div class="chart-wrapper" ref="rfmChartEl"></div>
        </div>

        <!-- 分群分布 -->
        <div class="panel-card">
          <div class="panel-title">用户分群</div>
          <div class="chart-wrapper" ref="segmentChartEl"></div>
        </div>
      </div>

      <!-- 中间 -->
      <div class="center-panel">
        <!-- 实时指标 -->
        <div class="panel-card">
          <div class="panel-title">核心运营指标</div>
          <div class="indicator-row">
            <div class="indicator-item">
              <div class="indicator-value" style="color: #409eff">{{ formatPercent(stats.repurchase_rate) }}</div>
              <div class="indicator-label">复购率</div>
            </div>
            <div class="indicator-item">
              <div class="indicator-value" style="color: #67c23a">{{ formatPercent(stats.conversion_rate) }}</div>
              <div class="indicator-label">转化率</div>
            </div>
            <div class="indicator-item">
              <div class="indicator-value" style="color: #e6a23c">¥{{ formatNumber(stats.avg_order_amount) }}</div>
              <div class="indicator-label">客单价</div>
            </div>
          </div>
        </div>

        <!-- 订单趋势 -->
        <div class="panel-card">
          <div class="panel-title">订单趋势</div>
          <div class="chart-wrapper" ref="orderTrendEl"></div>
        </div>

        <!-- 用户活跃趋势 -->
        <div class="panel-card">
          <div class="panel-title">用户活跃趋势</div>
          <div class="chart-wrapper" ref="activeTrendEl"></div>
        </div>
      </div>

      <!-- 右侧 -->
      <div class="right-panel">
        <!-- 品类销售分布 -->
        <div class="panel-card">
          <div class="panel-title">品类销售分布</div>
          <div class="chart-wrapper" ref="categoryChartEl"></div>
        </div>

        <!-- 营销效果 -->
        <div class="panel-card">
          <div class="panel-title">营销活动效果</div>
          <div class="campaign-list">
            <div v-for="campaign in campaigns" :key="campaign.campaign_id" class="campaign-item">
              <div class="campaign-name">{{ campaign.campaign_name }}</div>
              <div class="campaign-stats">
                <span>曝光: {{ campaign.exposure_count }}</span>
                <span>转化: {{ campaign.conversion_count }}</span>
                <span>CTR: {{ formatPercent(campaign.ctr) }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 热销商品 -->
        <div class="panel-card">
          <div class="panel-title">热销商品TOP5</div>
          <div class="product-list">
            <div v-for="(product, index) in topProducts" :key="product.product_id" class="product-item">
              <span class="product-rank" :class="'rank-' + (index + 1)">{{ index + 1 }}</span>
              <span class="product-name">{{ product.product_name }}</span>
              <span class="product-sales">销量: {{ product.sales_count }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import * as echarts from 'echarts'
import { dashboardAPI } from '@/api'

const currentTime = ref('')
let timer: number | null = null

const updateTime = () => {
  const now = new Date()
  currentTime.value = now.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
}

const stats = ref<any>({})
const topProducts = ref<any[]>([])
const campaigns = ref<any[]>([])

const formatNumber = (num: number) => {
  if (!num) return '0'
  if (num >= 100000000) return (num / 100000000).toFixed(1) + '亿'
  if (num >= 10000) return (num / 10000).toFixed(1) + '万'
  return num.toFixed(0)
}

const formatPercent = (num: number) => {
  if (!num) return '0%'
  return (num * 100).toFixed(2) + '%'
}

// 图表
let rfmChart: echarts.ECharts | null = null
let segmentChart: echarts.ECharts | null = null
let orderTrendChart: echarts.ECharts | null = null
let activeTrendChart: echarts.ECharts | null = null
let categoryChart: echarts.ECharts | null = null

const rfmChartEl = ref<HTMLElement>()
const segmentChartEl = ref<HTMLElement>()
const orderTrendEl = ref<HTMLElement>()
const activeTrendEl = ref<HTMLElement>()
const categoryChartEl = ref<HTMLElement>()

const loadData = async () => {
  try {
    const [statsRes, trendsRes, distRes, ordersRes, productsRes, campaignsRes] = await Promise.all([
      dashboardAPI.getStats(),
      dashboardAPI.getTrends(30),
      dashboardAPI.getDistributions(),
      dashboardAPI.getRecentOrders(10),
      dashboardAPI.getTopProducts(5),
      dashboardAPI.getCampaignStats()
    ])

    stats.value = statsRes
    topProducts.value = productsRes || []
    campaigns.value = campaignsRes || []

    updateCharts(distRes, trendsRes)
  } catch (error) {
    console.error('加载数据失败:', error)
  }
}

const updateCharts = (distRes: any, trendsRes: any) => {
  // RFM分布
  if (rfmChart && distRes.rfm_distribution) {
    rfmChart.setOption({
      tooltip: { trigger: 'item' },
      series: [{
        type: 'pie',
        radius: ['40%', '70%'],
        label: { show: true, formatter: '{b}\n{c}人' },
        data: distRes.rfm_distribution.labels?.map((name: string, i: number) => ({
          name,
          value: distRes.rfm_distribution.values?.[i] || 0
        })) || []
      }]
    })
  }

  // 分群分布
  if (segmentChart && distRes.segment_distribution) {
    segmentChart.setOption({
      tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
      grid: { left: 50, right: 20, top: 20, bottom: 30 },
      xAxis: { type: 'category', data: distRes.segment_distribution.labels || [], axisLabel: { color: '#909399' } },
      yAxis: { type: 'value', splitNumber: 5, axisLabel: { color: '#909399' }, splitLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } } },
      series: [{
        type: 'bar',
        data: distRes.segment_distribution.values || [],
        itemStyle: { color: '#409eff', borderRadius: [4, 4, 0, 0] }
      }]
    })
  }

  // 订单趋势
  if (orderTrendChart && trendsRes.order_trend) {
    orderTrendChart.setOption({
      tooltip: { trigger: 'axis' },
      grid: { left: 50, right: 20, top: 20, bottom: 30 },
      xAxis: { type: 'category', data: trendsRes.order_trend.map((t: any) => t.date), boundaryGap: false, axisLabel: { color: '#909399' } },
      yAxis: { type: 'value', splitNumber: 5, axisLabel: { color: '#909399' }, splitLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } } },
      series: [{
        type: 'line',
        smooth: true,
        data: trendsRes.order_trend.map((t: any) => t.order_amount),
        areaStyle: { color: 'rgba(64, 158, 255, 0.2)' },
        itemStyle: { color: '#409eff' }
      }]
    })
  }

  // 活跃趋势
  if (activeTrendChart && trendsRes.active_trend) {
    activeTrendChart.setOption({
      tooltip: { trigger: 'axis' },
      grid: { left: 50, right: 20, top: 20, bottom: 30 },
      xAxis: { type: 'category', data: trendsRes.active_trend.map((t: any) => t.date), boundaryGap: false, axisLabel: { color: '#909399' } },
      yAxis: { type: 'value', splitNumber: 5, axisLabel: { color: '#909399' }, splitLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } } },
      series: [{
        type: 'bar',
        data: trendsRes.active_trend.map((t: any) => t.active_users),
        itemStyle: { color: '#67c23a', borderRadius: [4, 4, 0, 0] }
      }]
    })
  }

  // 品类分布
  if (categoryChart && distRes.category_sales) {
    categoryChart.setOption({
      tooltip: { trigger: 'item' },
      series: [{
        type: 'pie',
        radius: '60%',
        label: { show: true, formatter: '{b}: ¥{c}' },
        data: distRes.category_sales.labels?.map((name: string, i: number) => ({
          name,
          value: distRes.category_sales.values?.[i] || 0
        })) || []
      }]
    })
  }
}

const initCharts = () => {
  rfmChart = echarts.init(rfmChartEl.value!)
  segmentChart = echarts.init(segmentChartEl.value!)
  orderTrendChart = echarts.init(orderTrendEl.value!)
  activeTrendChart = echarts.init(activeTrendEl.value!)
  categoryChart = echarts.init(categoryChartEl.value!)

  window.addEventListener('resize', () => {
    rfmChart?.resize()
    segmentChart?.resize()
    orderTrendChart?.resize()
    activeTrendChart?.resize()
    categoryChart?.resize()
  })
}

onMounted(() => {
  updateTime()
  timer = window.setInterval(updateTime, 1000)

  loadData()
  initCharts()
})

onUnmounted(() => {
  if (timer) clearInterval(timer)
})
</script>

<style scoped>
.visualization-container {
  width: 100vw;
  height: 100vh;
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
  color: #fff;
  overflow: hidden;
}

.header {
  height: 80px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 40px;
  background: rgba(0, 0, 0, 0.3);
}

.header h1 {
  font-size: 28px;
  color: #409eff;
  margin: 0;
}

.header-time {
  font-size: 18px;
  color: #909399;
}

.content {
  display: flex;
  height: calc(100vh - 80px);
  padding: 20px;
  gap: 20px;
}

.left-panel, .right-panel {
  width: 25%;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.center-panel {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.panel-card {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 8px;
  padding: 16px;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.panel-title {
  font-size: 16px;
  font-weight: 500;
  margin-bottom: 16px;
  color: #409eff;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  padding-bottom: 8px;
}

.stat-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}

.stat-box {
  text-align: center;
  padding: 12px;
  background: rgba(64, 158, 255, 0.1);
  border-radius: 4px;
}

.stat-value {
  font-size: 20px;
  font-weight: bold;
  color: #409eff;
}

.stat-label {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.chart-wrapper {
  height: 150px;
}

.indicator-row {
  display: flex;
  justify-content: space-around;
}

.indicator-item {
  text-align: center;
}

.indicator-value {
  font-size: 32px;
  font-weight: bold;
}

.indicator-label {
  font-size: 14px;
  color: #909399;
  margin-top: 8px;
}

.campaign-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.campaign-item {
  padding: 8px;
  background: rgba(103, 194, 58, 0.1);
  border-radius: 4px;
}

.campaign-name {
  font-size: 14px;
  margin-bottom: 4px;
}

.campaign-stats {
  display: flex;
  gap: 12px;
  font-size: 12px;
  color: #909399;
}

.product-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.product-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px;
  background: rgba(230, 162, 60, 0.1);
  border-radius: 4px;
}

.product-rank {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: bold;
}

.rank-1 { background: #ffd700; color: #000; }
.rank-2 { background: #c0c0c0; color: #000; }
.rank-3 { background: #cd7f32; color: #000; }
.rank-4, .rank-5 { background: #409eff; color: #fff; }

.product-name {
  flex: 1;
  font-size: 13px;
}

.product-sales {
  font-size: 12px;
  color: #67c23a;
}
</style>
