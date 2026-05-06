import axios from 'axios'
import { ElMessage } from 'element-plus'

const request = axios.create({
  baseURL: '/api/v1',
  timeout: 30000
})

// 响应拦截器
request.interceptors.response.use(
  response => {
    const res = response.data
    if (res.success === false) {
      ElMessage.error(res.message || '请求失败')
      return Promise.reject(res)
    }
    return res
  },
  error => {
    ElMessage.error(error.message || '网络请求失败')
    return Promise.reject(error)
  }
)

export default request

// 仪表盘API
export const dashboardAPI = {
  getStats: () => request.get('/dashboard/stats'),
  getTrends: (days?: number) => request.get('/dashboard/trends', { params: { days } }),
  getDistributions: () => request.get('/dashboard/distribution'),
  getRecentOrders: (limit?: number) => request.get('/dashboard/recent-orders', { params: { limit } }),
  getTopProducts: (limit?: number) => request.get('/dashboard/top-products', { params: { limit } }),
  getCampaignStats: () => request.get('/dashboard/campaign-stats')
}

// 数据导入API
export const dataAPI = {
  importData: (tableType: string, file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('table_type', tableType)
    return request.post('/data/import', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },
  listData: (tableType: string, page?: number, pageSize?: number) =>
    request.get(`/data/list/${tableType}`, { params: { page, page_size: pageSize } }),
  getTableStats: (tableType: string) => request.get(`/data/stats/${tableType}`),
  clearTable: (tableType: string) => request.delete(`/data/clear/${tableType}`)
}

// 数据预处理API
export const preprocessingAPI = {
  cleanData: (tableType: string, operations: string[]) =>
    request.post('/preprocessing/clean', { table_type: tableType, operations }),
  generateFeatures: (userId?: number) =>
    request.post('/preprocessing/generate-features', null, { params: { user_id: userId } }),
  getFeaturePreview: (userId?: number) =>
    request.get('/preprocessing/feature-preview', { params: { user_id: userId } }),
  getDataQuality: () => request.get('/preprocessing/data-quality')
}

// 用户画像API
export const profileAPI = {
  generateProfiles: (userId?: number) =>
    request.post('/profiles/generate', null, { params: { user_id: userId } }),
  listProfiles: (params: any) => request.get('/profiles/list', { params }),
  getProfileDetail: (userId: number) => request.get(`/profiles/detail/${userId}`),
  getProfileDistribution: () => request.get('/profiles/distribution')
}

// 用户分群API
export const segmentAPI = {
  performClustering: (nClusters: number) =>
    request.post('/segments/cluster', null, { params: { n_clusters: nClusters } }),
  listSegments: (params: any) => request.get('/segments/list', { params }),
  getSegmentStats: () => request.get('/segments/stats'),
  getSegmentRadar: (segmentName: string) => request.get(`/segments/radar/${segmentName}`),
  getSegmentDistributionChart: () => request.get('/segments/distribution-chart')
}

// RFM分析API
export const rfmAPI = {
  calculateRFM: () => request.post('/rfm/calculate'),
  listRFMScores: (params: any) => request.get('/rfm/list', { params }),
  getRFMLevels: () => request.get('/rfm/levels'),
  getRFMDistribution: () => request.get('/rfm/distribution'),
  getTopRFMUsers: (params: any) => request.get('/rfm/top-users', { params })
}

// 消费倾向预测API
export const predictionAPI = {
  trainModel: (params: any) => request.post('/predictions/train', null, { params }),
  makePredictions: (userId?: number) =>
    request.post('/predictions/predict', null, { params: { user_id: userId } }),
  listPredictions: (params: any) => request.get('/predictions/list', { params }),
  getPredictionStats: () => request.get('/predictions/stats'),
  getHighPotentialUsers: (limit?: number) =>
    request.get('/predictions/high-potential', { params: { limit } })
}

// 营销策略API
export const strategyAPI = {
  generateStrategies: (params: any) =>
    request.post('/strategies/generate', null, { params }),
  listStrategies: (params: any) => request.get('/strategies/list', { params }),
  getStrategyDetail: (userId: number) => request.get(`/strategies/detail/${userId}`),
  getSegmentSummary: () => request.get('/strategies/segment-summary'),
  getChannelDistribution: () => request.get('/strategies/channel-distribution'),
  getGoalDistribution: () => request.get('/strategies/goal-distribution')
}

// 实验分析API
export const experimentAPI = {
  listExperiments: (params: any) => request.get('/experiments/list', { params }),
  getExperimentDetail: (experimentId: number) =>
    request.get(`/experiments/detail/${experimentId}`),
  getExperimentComparison: (experimentId: number) =>
    request.get(`/experiments/comparison-chart/${experimentId}`),
  initDemoExperiments: () => request.post('/experiments/init-demo')
}

// 导出API
export const exportAPI = {
  exportProfiles: (format: string = 'csv') =>
    window.open(`/api/v1/export/profiles?format=${format}`, '_blank'),
  exportSegments: (format: string = 'csv') =>
    window.open(`/api/v1/export/segments?format=${format}`, '_blank'),
  exportRFM: (format: string = 'csv') =>
    window.open(`/api/v1/export/rfm?format=${format}`, '_blank'),
  exportStrategies: (format: string = 'csv') =>
    window.open(`/api/v1/export/strategies?format=${format}`, '_blank'),
  exportOrders: (format: string = 'csv', status?: string) =>
    window.open(`/api/v1/export/orders?format=${format}&status=${status || ''}`, '_blank')
}
