<template>
  <div class="page-container">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>数据导入</span>
          <el-button type="primary" @click="initDemoData">
            <el-icon><Refresh /></el-icon>
            初始化演示数据
          </el-button>
        </div>
      </template>

      <el-tabs v-model="activeTab">
        <!-- 用户数据 -->
        <el-tab-pane label="用户数据" name="users">
          <el-upload
            drag
            :auto-upload="false"
            :limit="1"
            accept=".csv,.xlsx,.xls"
            :on-change="(file) => handleFileChange(file, 'users')"
          >
            <el-icon class="el-icon--upload"><upload-filled /></el-icon>
            <div class="el-upload__text">拖拽文件到此处或<em>点击上传</em></div>
            <template #tip>
              <div class="el-upload__tip">支持CSV、Excel格式</div>
            </template>
          </el-upload>
          <el-button type="success" @click="importData('users')" :loading="importing">
            导入用户数据
          </el-button>
          <el-divider />
          <h4>当前用户数据</h4>
          <el-table :data="tableData" v-loading="loading">
            <el-table-column prop="user_id" label="用户ID" width="80" />
            <el-table-column prop="username" label="用户名" />
            <el-table-column prop="gender" label="性别" width="80" />
            <el-table-column prop="age" label="年龄" width="80" />
            <el-table-column prop="province" label="省份" />
            <el-table-column prop="city" label="城市" />
            <el-table-column prop="total_spent" label="累计消费">
              <template #default="{ row }">¥{{ row.total_spent }}</template>
            </el-table-column>
            <el-table-column prop="user_level" label="会员等级" />
          </el-table>
          <el-pagination
            v-model:current-page="page"
            :page-size="pageSize"
            :total="total"
            layout="total, prev, pager, next"
            @current-change="loadData"
          />
        </el-tab-pane>

        <!-- 订单数据 -->
        <el-tab-pane label="订单数据" name="orders">
          <el-upload drag :auto-upload="false" :limit="1" accept=".csv,.xlsx,.xls"
            :on-change="(file) => handleFileChange(file, 'orders')">
            <el-icon class="el-icon--upload"><upload-filled /></el-icon>
            <div class="el-upload__text">拖拽文件到此处或<em>点击上传</em></div>
          </el-upload>
          <el-button type="success" @click="importData('orders')" :loading="importing">导入订单数据</el-button>
          <el-divider />
          <el-table :data="tableData" v-loading="loading">
            <el-table-column prop="order_id" label="订单ID" width="80" />
            <el-table-column prop="order_no" label="订单号" />
            <el-table-column prop="user_id" label="用户ID" width="80" />
            <el-table-column prop="total_amount" label="订单总额">
              <template #default="{ row }">¥{{ row.total_amount }}</template>
            </el-table-column>
            <el-table-column prop="actual_amount" label="实付金额">
              <template #default="{ row }">¥{{ row.actual_amount }}</template>
            </el-table-column>
            <el-table-column prop="status" label="状态">
              <template #default="{ row }">
                <el-tag :type="getStatusType(row.status)">{{ row.status }}</el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>

        <!-- 商品数据 -->
        <el-tab-pane label="商品数据" name="products">
          <el-upload drag :auto-upload="false" :limit="1" accept=".csv,.xlsx,.xls"
            :on-change="(file) => handleFileChange(file, 'products')">
            <el-icon class="el-icon--upload"><upload-filled /></el-icon>
            <div class="el-upload__text">拖拽文件到此处或<em>点击上传</em></div>
          </el-upload>
          <el-button type="success" @click="importData('products')" :loading="importing">导入商品数据</el-button>
        </el-tab-pane>

        <!-- 行为数据 -->
        <el-tab-pane label="行为数据" name="behaviors">
          <el-upload drag :auto-upload="false" :limit="1" accept=".csv,.xlsx,.xls"
            :on-change="(file) => handleFileChange(file, 'behaviors')">
            <el-icon class="el-icon--upload"><upload-filled /></el-icon>
            <div class="el-upload__text">拖拽文件到此处或<em>点击上传</em></div>
          </el-upload>
          <el-button type="success" @click="importData('behaviors')" :loading="importing">导入行为数据</el-button>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { dataAPI } from '@/api'
import { ElMessage } from 'element-plus'

const activeTab = ref('users')
const loading = ref(false)
const importing = ref(false)
const tableData = ref<any[]>([])
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const uploadedFiles = ref<Record<string, any>>({})

const handleFileChange = (file: any, tableType: string) => {
  uploadedFiles.value[tableType] = file.raw
}

const importData = async (tableType: string) => {
  const file = uploadedFiles.value[tableType]
  if (!file) {
    ElMessage.warning('请先选择文件')
    return
  }
  importing.value = true
  try {
    const res = await dataAPI.importData(tableType, file)
    if (res.success) {
      ElMessage.success(res.message)
      loadData()
    }
  } finally {
    importing.value = false
  }
}

const loadData = async () => {
  loading.value = true
  try {
    const res = await dataAPI.listData(activeTab.value, page.value, pageSize.value)
    tableData.value = res.data || []
    total.value = res.total || 0
  } catch (error) {
    console.error('加载数据失败:', error)
  } finally {
    loading.value = false
  }
}

const initDemoData = async () => {
  try {
    ElMessage.info('正在初始化演示数据，请稍候...')
    const response = await fetch('/api/v1/seed-data', { method: 'POST' })
    if (response.ok) {
      ElMessage.success('演示数据初始化成功')
      loadData()
    }
  } catch (error) {
    // 如果后端没有这个接口，显示提示
    ElMessage.info('请运行后端 seed_data.py 脚本生成演示数据')
  }
}

const getStatusType = (status: string) => {
  const map: Record<string, string> = { pending: 'warning', paid: 'success', delivered: 'info' }
  return map[status] || 'info'
}

onMounted(() => {
  loadData()
})
</script>
