<template>
  <div class="page-container">
    <el-card shadow="hover">
      <template #header>
        <div class="flex-between">
          <span>改进型RFM用户价值评估</span>
          <div>
            <el-button type="primary" @click="calculateRFM" :loading="calculating">
              <el-icon><Refresh /></el-icon>
              执行RFM分析
            </el-button>
            <el-button @click="exportData">导出</el-button>
          </div>
        </div>
      </template>

      <!-- RFM评分规则 -->
      <el-alert title="RFM评分体系说明" type="info" :closable="false" style="margin-bottom: 20px">
        <template #default>
          <p><b>R</b> - Recency（最近一次消费）：越近越高分</p>
          <p><b>F</b> - Frequency（消费频率）：越多越高分</p>
          <p><b>M</b> - Monetary（消费金额）：越多越高分</p>
          <p><b>S</b> - Scene Contribution（场景贡献度）：购买转化行为占比</p>
          <p><b>I</b> - Interaction Frequency（互动频率）：浏览/收藏/加购次数</p>
        </template>
      </el-alert>

      <!-- 等级分布 -->
      <el-row :gutter="20" style="margin-bottom: 20px">
        <el-col :span="12">
          <div class="chart-container" ref="levelChartEl"></div>
        </el-col>
        <el-col :span="12">
          <div class="chart-container" ref="scoreChartEl"></div>
        </el-col>
      </el-row>

      <!-- 等级说明 -->
      <el-row :gutter="20" style="margin-bottom: 20px">
        <el-col :span="6" v-for="level in levelStats" :key="level.level_name">
          <el-card shadow="hover" :body-style="{ padding: '20px' }">
            <div class="level-card">
              <div class="level-name">{{ level.level_name }}</div>
              <div class="level-count">{{ level.user_count }} 人</div>
              <div class="level-percent">{{ level.percentage }}%</div>
              <div class="level-desc">{{ level.level_description }}</div>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 用户排名 -->
      <h4>RFM评分排名TOP20</h4>
      <el-table :data="topUsers" stripe>
        <el-table-column type="index" label="排名" width="60" />
        <el-table-column prop="user_id" label="用户ID" width="80" />
        <el-table-column prop="username" label="用户名" width="100" />
        <el-table-column label="R评分" width="80">
          <template #default="{ row }">
            <el-tag type="success">{{ row.recency_score }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="F评分" width="80">
          <template #default="{ row }">
            <el-tag type="success">{{ row.frequency_score }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="M评分" width="80">
          <template #default="{ row }">
            <el-tag type="success">{{ row.monetary_score }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="S评分" width="80">
          <template #default="{ row }">
            <el-tag type="warning">{{ row.scene_score }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="I评分" width="80">
          <template #default="{ row }">
            <el-tag type="warning">{{ row.interaction_score }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="total_score" label="总分" width="80">
          <template #default="{ row }">
            <b style="color: #409eff">{{ row.total_score?.toFixed(2) }}</b>
          </template>
        </el-table-column>
        <el-table-column prop="rfm_level" label="用户等级" width="120">
          <template #default="{ row }">
            <el-tag :type="getLevelType(row.rfm_level)">{{ row.rfm_level }}</el-tag>
          </template>
        </el-table-column>
      </el-table>

      <el-divider />

      <!-- 全部RFM用户 -->
      <h4>全部RFM用户列表</h4>
      <div class="table-operations">
        <el-select v-model="levelFilter" placeholder="筛选等级" clearable @change="loadRFMScores">
          <el-option label="核心高价值用户" value="核心高价值用户" />
          <el-option label="重点发展用户" value="重点发展用户" />
          <el-option label="一般维系用户" value="一般维系用户" />
          <el-option label="流失风险用户" value="流失风险用户" />
        </el-select>
      </div>

      <el-table :data="rfmScores" v-loading="loading" stripe>
        <el-table-column prop="user_id" label="用户ID" width="80" />
        <el-table-column prop="username" label="用户名" width="100" />
        <el-table-column prop="recency" label="最近消费(天)" width="120" />
        <el-table-column prop="frequency" label="消费频次" width="100" />
        <el-table-column prop="monetary" label="消费金额" width="120">
          <template #default="{ row }">¥{{ row.monetary?.toFixed(2) }}</template>
        </el-table-column>
        <el-table-column prop="scene_contribution" label="场景贡献度" width="120">
          <template #default="{ row }">{{ (row.scene_contribution * 100).toFixed(1) }}%</template>
        </el-table-column>
        <el-table-column prop="interaction_frequency" label="互动频率" width="100" />
        <el-table-column prop="total_score" label="总分" width="80">
          <template #default="{ row }">{{ row.total_score?.toFixed(2) }}</template>
        </el-table-column>
        <el-table-column prop="rfm_level" label="等级" width="120">
          <template #default="{ row }">
            <el-tag :type="getLevelType(row.rfm_level)">{{ row.rfm_level }}</el-tag>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="page"
        :page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="loadRFMScores"
      />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { rfmAPI, exportAPI } from '@/api'
import { ElMessage } from 'element-plus'

const calculating = ref(false)
const loading = ref(false)
const levelStats = ref<any[]>([])
const topUsers = ref<any[]>([])
const rfmScores = ref<any[]>([])
const levelFilter = ref('')
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)

let levelChart: echarts.ECharts | null = null
let scoreChart: echarts.ECharts | null = null
const levelChartEl = ref<HTMLElement>()
const scoreChartEl = ref<HTMLElement>()

const calculateRFM = async () => {
  calculating.value = true
  try {
    const res = await rfmAPI.calculateRFM()
    if (res.success) {
      ElMessage.success(res.message)
      loadLevelStats()
      loadTopUsers()
      loadRFMScores()
    }
  } finally {
    calculating.value = false
  }
}

const loadLevelStats = async () => {
  try {
    const res = await rfmAPI.getRFMLevels()
    levelStats.value = res.levels || []
    updateLevelChart()
  } catch (error) {
    console.error('加载等级统计失败:', error)
  }
}

const loadTopUsers = async () => {
  try {
    const res = await rfmAPI.getTopRFMUsers({ limit: 20 })
    topUsers.value = res.rankings || []
  } catch (error) {
    console.error('加载TOP用户失败:', error)
  }
}

const loadRFMScores = async () => {
  loading.value = true
  try {
    const res = await rfmAPI.listRFMScores({
      page: page.value,
      page_size: pageSize.value,
      rfm_level: levelFilter.value
    })
    rfmScores.value = res.scores || []
    total.value = res.total || 0
  } finally {
    loading.value = false
  }
}

const updateLevelChart = () => {
  if (!levelChart || levelStats.value.length === 0) return

  const colors = ['#ffd700', '#c0c0c0', '#cd7f32', '#808080']
  levelChart.setOption({
    tooltip: { trigger: 'item' },
    legend: { bottom: 0 },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
      label: { show: true, formatter: '{b}: {c}人' },
      data: levelStats.value.map((l, i) => ({
        name: l.level_name,
        value: l.user_count,
        itemStyle: { color: colors[i % colors.length] }
      }))
    }]
  })
}

const getLevelType = (level: string) => {
  const map: Record<string, string> = {
    '核心高价值用户': 'success',
    '重点发展用户': 'warning',
    '一般维系用户': 'info',
    '流失风险用户': 'danger'
  }
  return map[level] || 'info'
}

const exportData = () => {
  exportAPI.exportRFM()
}

onMounted(async () => {
  loadLevelStats()
  loadTopUsers()
  loadRFMScores()

  await nextTick()
  levelChart = echarts.init(levelChartEl.value!)
  window.addEventListener('resize', () => {
    levelChart?.resize()
    scoreChart?.resize()
  })
})
</script>

<style scoped>
.level-card {
  text-align: center;
}

.level-name {
  font-size: 16px;
  font-weight: bold;
  color: #303133;
}

.level-count {
  font-size: 28px;
  font-weight: bold;
  color: #409eff;
  margin: 10px 0;
}

.level-percent {
  font-size: 14px;
  color: #909399;
}

.level-desc {
  font-size: 12px;
  color: #606266;
  margin-top: 10px;
  line-height: 1.4;
}

.chart-container {
  height: 300px;
}
</style>
