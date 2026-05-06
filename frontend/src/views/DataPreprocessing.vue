<template>
  <div class="page-container">
    <el-card shadow="hover">
      <template #header>
        <span>数据预处理</span>
      </template>

      <el-alert title="数据预处理说明" type="info" :closable="false" style="margin-bottom: 20px">
        <template #default>
          <p>1. 去重：移除重复的记录</p>
          <p>2. 缺失值处理：将空值填充为默认值或0</p>
          <p>3. 异常值处理：移除超出合理范围的数值</p>
          <p>4. 字段标准化：统一字段格式和编码</p>
        </template>
      </el-alert>

      <el-row :gutter="20">
        <el-col :span="12">
          <el-card shadow="hover">
            <template #header>
              <span>数据清洗</span>
            </template>
            <el-form label-width="120px">
              <el-form-item label="选择数据表">
                <el-select v-model="cleanForm.tableType" placeholder="请选择">
                  <el-option label="用户表" value="users" />
                  <el-option label="订单表" value="orders" />
                  <el-option label="商品表" value="products" />
                  <el-option label="行为表" value="behaviors" />
                </el-select>
              </el-form-item>
              <el-form-item label="清洗操作">
                <el-checkbox-group v-model="cleanForm.operations">
                  <el-checkbox label="remove_duplicates">去重</el-checkbox>
                  <el-checkbox label="handle_missing">缺失值处理</el-checkbox>
                  <el-checkbox label="handle_outliers">异常值处理</el-checkbox>
                  <el-checkbox label="standardize">字段标准化</el-checkbox>
                </el-checkbox-group>
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="executeClean" :loading="cleaning">
                  执行清洗
                </el-button>
              </el-form-item>
            </el-form>

            <el-divider />

            <div v-if="cleanResult">
              <h4>清洗结果</h4>
              <el-descriptions :column="2" border>
                <el-descriptions-item label="原始记录数">{{ cleanResult.original_count }}</el-descriptions-item>
                <el-descriptions-item label="清洗后记录数">{{ cleanResult.after_clean_count }}</el-descriptions-item>
                <el-descriptions-item label="移除重复">{{ cleanResult.clean_stats.removed_duplicates }}</el-descriptions-item>
                <el-descriptions-item label="填充缺失">{{ cleanResult.clean_stats.filled_missing }}</el-descriptions-item>
                <el-descriptions-item label="处理异常">{{ cleanResult.clean_stats.handled_outliers }}</el-descriptions-item>
              </el-descriptions>
            </div>
          </el-card>
        </el-col>

        <el-col :span="12">
          <el-card shadow="hover">
            <template #header>
              <span>特征工程</span>
            </template>
            <el-alert title="一键生成画像特征" type="success" :closable="false" style="margin-bottom: 20px">
              基于用户行为数据，自动计算消费次数、金额、偏好等特征
            </el-alert>
            <el-button type="primary" @click="generateFeatures" :loading="generating">
              <el-icon><MagicStick /></el-icon>
              一键生成画像特征
            </el-button>

            <el-divider />

            <div v-if="featurePreview.length > 0">
              <h4>特征预览</h4>
              <el-table :data="featurePreview" size="small" max-height="300">
                <el-table-column prop="username" label="用户" width="100" />
                <el-table-column prop="total_orders" label="订单数" />
                <el-table-column prop="total_spent" label="消费金额">
                  <template #default="{ row }">¥{{ row.total_spent?.toFixed(2) }}</template>
                </el-table-column>
                <el-table-column prop="activity_level" label="活跃度" />
                <el-table-column prop="favorite_category" label="偏好品类" />
              </el-table>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { preprocessingAPI } from '@/api'
import { ElMessage } from 'element-plus'

const cleanForm = ref({
  tableType: 'users',
  operations: ['remove_duplicates', 'handle_missing']
})
const cleaning = ref(false)
const cleanResult = ref<any>(null)

const executeClean = async () => {
  if (cleanForm.value.operations.length === 0) {
    ElMessage.warning('请至少选择一项清洗操作')
    return
  }
  cleaning.value = true
  try {
    const res = await preprocessingAPI.cleanData(cleanForm.value.tableType, cleanForm.value.operations)
    if (res.success) {
      cleanResult.value = res
      ElMessage.success('数据清洗完成')
    }
  } finally {
    cleaning.value = false
  }
}

const generating = ref(false)
const featurePreview = ref<any[]>([])

const generateFeatures = async () => {
  generating.value = true
  try {
    await preprocessingAPI.generateFeatures()
    ElMessage.success('特征生成完成')
    loadFeaturePreview()
  } finally {
    generating.value = false
  }
}

const loadFeaturePreview = async () => {
  try {
    const res = await preprocessingAPI.getFeaturePreview()
    featurePreview.value = res.previews || []
  } catch (error) {
    console.error('加载特征预览失败:', error)
  }
}
</script>
