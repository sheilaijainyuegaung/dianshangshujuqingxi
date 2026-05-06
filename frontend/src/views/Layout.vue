<template>
  <el-container class="layout-container">
    <!-- 侧边栏 -->
    <el-aside width="220px" class="sidebar">
      <div class="logo">
        <el-icon><Shop /></el-icon>
        <span>用户画像系统</span>
      </div>
      <el-menu
        :default-active="currentRoute"
        class="sidebar-menu"
        :router="true"
        background-color="#304156"
        text-color="#bfcbd9"
        active-text-color="#409EFF"
      >
        <el-menu-item index="/dashboard">
          <el-icon><DataAnalysis /></el-icon>
          <span>系统首页</span>
        </el-menu-item>
        <el-menu-item index="/data-import">
          <el-icon><Upload /></el-icon>
          <span>数据导入</span>
        </el-menu-item>
        <el-menu-item index="/preprocessing">
          <el-icon><Setting /></el-icon>
          <span>数据预处理</span>
        </el-menu-item>
        <el-menu-item index="/profiles">
          <el-icon><User /></el-icon>
          <span>用户画像</span>
        </el-menu-item>
        <el-menu-item index="/segments">
          <el-icon><Grid /></el-icon>
          <span>用户分群</span>
        </el-menu-item>
        <el-menu-item index="/rfm">
          <el-icon><TrendCharts /></el-icon>
          <span>RFM分析</span>
        </el-menu-item>
        <el-menu-item index="/predictions">
          <el-icon><MagicStick /></el-icon>
          <span>消费倾向预测</span>
        </el-menu-item>
        <el-menu-item index="/strategies">
          <el-icon><Document /></el-icon>
          <span>营销策略中心</span>
        </el-menu-item>
        <el-menu-item index="/experiments">
          <el-icon><DataLine /></el-icon>
          <span>实验分析</span>
        </el-menu-item>
        <el-menu-item index="/visualization">
          <el-icon><Monitor /></el-icon>
          <span>数据可视化大屏</span>
        </el-menu-item>
      </el-menu>
    </el-aside>

    <el-container>
      <!-- 顶部导航 -->
      <el-header class="header">
        <div class="header-left">
          <el-breadcrumb separator="/">
            <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
            <el-breadcrumb-item>{{ currentTitle }}</el-breadcrumb-item>
          </el-breadcrumb>
        </div>
        <div class="header-right">
          <el-dropdown @command="handleCommand">
            <span class="user-info">
              <el-icon><UserFilled /></el-icon>
              <span>管理员</span>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                <el-dropdown-item command="settings">系统设置</el-dropdown-item>
                <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <!-- 主内容区 -->
      <el-main class="main-content">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

const currentRoute = computed(() => route.path)
const currentTitle = computed(() => (route.meta.title as string) || '首页')

const handleCommand = (command: string) => {
  switch (command) {
    case 'logout':
      ElMessage.success('已退出登录')
      break
    default:
      ElMessage.info('功能开发中')
  }
}
</script>

<style scoped>
.layout-container {
  height: 100vh;
}

.sidebar {
  background-color: #304156;
}

.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  color: #fff;
  font-size: 18px;
  font-weight: bold;
}

.logo .el-icon {
  font-size: 24px;
}

.sidebar-menu {
  border-right: none;
}

.header {
  background-color: #fff;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
  box-shadow: 0 1px 4px rgba(0, 21, 41, 0.08);
}

.header-left {
  display: flex;
  align-items: center;
}

.header-right {
  display: flex;
  align-items: center;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  color: #606266;
}

.user-info:hover {
  color: #409eff;
}

.main-content {
  background-color: #f5f7fa;
  padding: 20px;
  overflow-y: auto;
}
</style>
