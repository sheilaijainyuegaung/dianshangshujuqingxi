import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    component: () => import('@/views/Layout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard.vue'),
        meta: { title: '系统首页' }
      },
      {
        path: 'data-import',
        name: 'DataImport',
        component: () => import('@/views/DataImport.vue'),
        meta: { title: '数据导入' }
      },
      {
        path: 'preprocessing',
        name: 'Preprocessing',
        component: () => import('@/views/DataPreprocessing.vue'),
        meta: { title: '数据预处理' }
      },
      {
        path: 'profiles',
        name: 'Profiles',
        component: () => import('@/views/UserProfile.vue'),
        meta: { title: '用户画像' }
      },
      {
        path: 'segments',
        name: 'Segments',
        component: () => import('@/views/UserSegment.vue'),
        meta: { title: '用户分群' }
      },
      {
        path: 'rfm',
        name: 'RFM',
        component: () => import('@/views/UserRFMS.vue'),
        meta: { title: 'RFM分析' }
      },
      {
        path: 'predictions',
        name: 'Predictions',
        component: () => import('@/views/Prediction.vue'),
        meta: { title: '消费倾向预测' }
      },
      {
        path: 'strategies',
        name: 'Strategies',
        component: () => import('@/views/StrategyCenter.vue'),
        meta: { title: '营销策略中心' }
      },
      {
        path: 'experiments',
        name: 'Experiments',
        component: () => import('@/views/Experiment.vue'),
        meta: { title: '实验分析' }
      },
      {
        path: 'visualization',
        name: 'Visualization',
        component: () => import('@/views/DataVisualization.vue'),
        meta: { title: '数据可视化大屏' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
