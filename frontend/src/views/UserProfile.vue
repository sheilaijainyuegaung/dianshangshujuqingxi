<template>
  <div class="page-container">
    <el-card shadow="hover">
      <template #header>
        <div class="flex-between">
          <span>用户画像</span>
          <div>
            <el-button type="primary" @click="generateProfiles" :loading="generating">
              <el-icon><Refresh /></el-icon>
              生成画像
            </el-button>
            <el-button @click="exportData">
              <el-icon><Download /></el-icon>
              导出
            </el-button>
          </div>
        </div>
      </template>

      <!-- 筛选条件 -->
      <div class="table-operations">
        <el-select v-model="filters.activity_level" placeholder="活跃度" clearable @change="loadProfiles">
          <el-option label="高活跃" value="高活跃" />
          <el-option label="中活跃" value="中活跃" />
          <el-option label="低活跃" value="低活跃" />
          <el-option label="沉睡" value="沉睡" />
        </el-select>
        <el-select v-model="filters.consumption_frequency" placeholder="消费频率" clearable @change="loadProfiles">
          <el-option label="高频" value="高频" />
          <el-option label="中频" value="中频" />
          <el-option label="低频" value="低频" />
        </el-select>
        <el-button @click="loadProfiles">刷新</el-button>
      </div>

      <!-- 画像列表 -->
      <el-table :data="profiles" v-loading="loading" stripe>
        <el-table-column prop="user_id" label="用户ID" width="80" />
        <el-table-column prop="username" label="用户名" width="100" />
        <el-table-column prop="gender" label="性别" width="60" />
        <el-table-column prop="age_group" label="年龄段" width="100" />
        <el-table-column prop="activity_level" label="活跃度" width="100">
          <template #default="{ row }">
            <el-tag :type="getActivityType(row.activity_level)">{{ row.activity_level }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="consumption_frequency" label="消费频率" width="100" />
        <el-table-column prop="avg_order_amount" label="平均客单价" width="120">
          <template #default="{ row }">¥{{ row.avg_order_amount?.toFixed(2) }}</template>
        </el-table-column>
        <el-table-column prop="favorite_category" label="偏好品类" width="100" />
        <el-table-column prop="price_sensitivity" label="价格敏感度" width="100" />
        <el-table-column prop="preferred_time_slot" label="偏好时段" width="120" />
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
        @current-change="loadProfiles"
      />
    </el-card>

    <!-- 画像详情弹窗 -->
    <el-dialog v-model="detailVisible" title="用户画像详情" width="700px">
      <div v-if="currentProfile">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="用户ID">{{ currentProfile.user_id }}</el-descriptions-item>
          <el-descriptions-item label="用户名">{{ currentProfile.username }}</el-descriptions-item>
          <el-descriptions-item label="性别">{{ currentProfile.gender }}</el-descriptions-item>
          <el-descriptions-item label="年龄段">{{ currentProfile.age_group }}</el-descriptions-item>
          <el-descriptions-item label="省份">{{ currentProfile.province }}</el-descriptions-item>
          <el-descriptions-item label="活跃度">
            <el-tag :type="getActivityType(currentProfile.activity_level)">
              {{ currentProfile.activity_level }}
            </el-tag>
          </el-descriptions-item>
        </el-descriptions>

        <el-divider>行为统计</el-divider>

        <el-row :gutter="20">
          <el-col :span="8">
            <div class="stat-item">
              <div class="stat-label">累计订单</div>
              <div class="stat-value">{{ currentProfile.total_orders }}</div>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="stat-item">
              <div class="stat-label">累计消费</div>
              <div class="stat-value">¥{{ currentProfile.total_spent?.toFixed(2) }}</div>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="stat-item">
              <div class="stat-label">转化率</div>
              <div class="stat-value">{{ (currentProfile.conversion_rate * 100).toFixed(2) }}%</div>
            </div>
          </el-col>
        </el-row>

        <el-divider>标签解释</el-divider>

        <el-table :data="currentProfile.tags" size="small">
          <el-table-column prop="tag_name" label="标签名称" width="100" />
          <el-table-column prop="tag_value" label="标签值" width="120" />
          <el-table-column prop="tag_source" label="来源说明" />
          <el-table-column prop="confidence" label="置信度" width="80">
            <template #default="{ row }">{{ (row.confidence * 100).toFixed(0) }}%</template>
          </el-table-column>
        </el-table>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { profileAPI, exportAPI } from '@/api'
import { ElMessage } from 'element-plus'

const loading = ref(false)
const generating = ref(false)
const profiles = ref<any[]>([])
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)
const filters = ref({
  activity_level: '',
  consumption_frequency: '',
  favorite_category: ''
})

const loadProfiles = async () => {
  loading.value = true
  try {
    const res = await profileAPI.listProfiles({
      page: page.value,
      page_size: pageSize.value,
      activity_level: filters.value.activity_level,
      consumption_frequency: filters.value.consumption_frequency
    })
    profiles.value = res.profiles || []
    total.value = res.total || 0
  } catch (error) {
    console.error('加载画像失败:', error)
  } finally {
    loading.value = false
  }
}

const generateProfiles = async () => {
  generating.value = true
  try {
    const res = await profileAPI.generateProfiles()
    if (res.success) {
      ElMessage.success(res.message)
      loadProfiles()
    }
  } finally {
    generating.value = false
  }
}

const exportData = () => {
  exportAPI.exportProfiles()
}

const detailVisible = ref(false)
const currentProfile = ref<any>(null)

const showDetail = (row: any) => {
  currentProfile.value = row
  detailVisible.value = true
}

const getActivityType = (level: string) => {
  const map: Record<string, string> = {
    '高活跃': 'success',
    '中活跃': 'warning',
    '低活跃': 'danger',
    '沉睡': 'info'
  }
  return map[level] || 'info'
}

onMounted(() => {
  loadProfiles()
})
</script>

<style scoped>
.stat-item {
  text-align: center;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 4px;
}

.stat-label {
  font-size: 14px;
  color: #909399;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #409eff;
  margin-top: 8px;
}
</style>
