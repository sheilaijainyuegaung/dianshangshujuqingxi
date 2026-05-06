import request from './index'

// 系统API
export const systemAPI = {
  // 初始化数据库和演示数据
  initData: () => request.post('/system/init-data'),

  // 运行算法
  runAlgorithm: (name: string) => request.post(`/system/run-algorithm/${name}`),

  // 运行所有算法
  runAllAlgorithms: () => request.post('/system/run-algorithm/all'),

  // 获取系统状态
  getStatus: () => request.get('/system/status')
}
