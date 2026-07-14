<template>
  <div class="layout">
    <!-- 侧边栏 -->
    <aside class="sidebar" :class="{ collapsed: sidebarCollapsed }">
      <div class="logo">
        <div class="logo-icon">
          <svg width="36" height="36" viewBox="0 0 36 36" fill="none">
            <defs>
              <linearGradient id="logoGlow" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stop-color="#a855f7"/>
                <stop offset="50%" stop-color="#ec4899"/>
                <stop offset="100%" stop-color="#06b6d4"/>
              </linearGradient>
              <filter id="glow">
                <feGaussianBlur stdDeviation="2" result="coloredBlur"/>
                <feMerge>
                  <feMergeNode in="coloredBlur"/>
                  <feMergeNode in="SourceGraphic"/>
                </feMerge>
              </filter>
            </defs>
            <rect width="36" height="36" rx="10" fill="#1a1a2e" filter="url(#glow)"/>
            <path d="M18 8L24 14V22L18 28L12 22V14L18 8Z" stroke="url(#logoGlow)" stroke-width="2" fill="none" filter="url(#glow)"/>
            <circle cx="18" cy="17" r="4" fill="url(#logoGlow)" filter="url(#glow)"/>
          </svg>
        </div>
        <span v-if="!sidebarCollapsed" class="logo-text">智会助手</span>
      </div>

      <nav class="nav-menu">
        <router-link to="/" class="nav-item" :class="{ active: route.path === '/' }">
          <div class="nav-icon">
            <el-icon :size="22"><HomeFilled /></el-icon>
          </div>
          <span v-if="!sidebarCollapsed" class="nav-text">会议纪要</span>
          <div v-if="route.path === '/'" class="nav-glow"></div>
        </router-link>

        <router-link to="/speakers" class="nav-item" :class="{ active: route.path === '/speakers' }">
          <div class="nav-icon">
            <el-icon :size="22"><UserFilled /></el-icon>
          </div>
          <span v-if="!sidebarCollapsed" class="nav-text">声纹管理</span>
          <div v-if="route.path === '/speakers'" class="nav-glow"></div>
        </router-link>

        <router-link to="/history" class="nav-item" :class="{ active: route.path === '/history' }">
          <div class="nav-icon">
            <el-icon :size="22"><Document /></el-icon>
          </div>
          <span v-if="!sidebarCollapsed" class="nav-text">历史记录</span>
          <div v-if="route.path === '/history'" class="nav-glow"></div>
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <button class="collapse-btn" @click="toggleSidebar">
          <el-icon :size="18">
            <Fold v-if="!sidebarCollapsed" />
            <Expand v-else />
          </el-icon>
        </button>
      </div>
    </aside>

    <!-- 主内容区 -->
    <main class="main" :class="{ 'sidebar-collapsed': sidebarCollapsed }">
      <!-- 顶部栏 -->
      <header class="header">
        <div class="header-left">
          <h1 class="page-title">{{ currentTitle }}</h1>
        </div>
        <div class="header-right">
          <el-switch
            v-model="isDark"
            inline-prompt
            :active-icon="Moon"
            :inactive-icon="Sunny"
            @change="toggleTheme"
          />
        </div>
      </header>

      <!-- 页面内容 -->
      <div class="content">
        <router-view v-slot="{ Component }">
          <transition name="page-fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { HomeFilled, UserFilled, Document, Moon, Sunny, Fold, Expand } from '@element-plus/icons-vue'

const route = useRoute()
const sidebarCollapsed = ref(false)

// 从localStorage读取主题设置，默认亮色模式
const getInitialTheme = () => {
  const saved = localStorage.getItem('theme')
  if (saved !== null) {
    return saved === 'dark'
  }
  // 默认使用亮色模式
  return false
}

const isDark = ref(getInitialTheme())

const currentTitle = computed(() => {
  const titles = { '/': '会议纪要', '/speakers': '声纹管理', '/history': '历史记录' }
  return titles[route.path] || '会议助手'
})

const toggleSidebar = () => {
  sidebarCollapsed.value = !sidebarCollapsed.value
}

const toggleTheme = (val) => {
  if (val) {
    document.documentElement.classList.remove('light')
    document.documentElement.classList.add('dark')
    localStorage.setItem('theme', 'dark')
  } else {
    document.documentElement.classList.remove('dark')
    document.documentElement.classList.add('light')
    localStorage.setItem('theme', 'light')
  }
}

// 初始化主题样式
onMounted(() => {
  if (isDark.value) {
    document.documentElement.classList.add('dark')
  } else {
    document.documentElement.classList.add('light')
  }
})
</script>

<style scoped>
/* ========== 布局基础结构 ========== */
.layout {
  display: flex;
  min-height: 100vh;
}

/* ========== 侧边栏基础结构 ========== */
.sidebar {
  width: 250px;
  display: flex;
  flex-direction: column;
  position: fixed;
  height: 100vh;
  z-index: 100;
  transition: width 0.3s ease;
}

.sidebar.collapsed {
  width: 72px;
}

/* Logo 基础结构 */
.logo {
  height: 80px;
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 0 20px;
}

.logo-icon {
  flex-shrink: 0;
}

.logo-text {
  font-size: 18px;
  font-weight: 700;
  white-space: nowrap;
}

/* 导航菜单基础结构 */
.nav-menu {
  flex: 1;
  padding: 24px 12px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.nav-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 14px 16px;
  border-radius: 14px;
  text-decoration: none;
  transition: all 0.35s cubic-bezier(0.4, 0, 0.2, 1);
  overflow: hidden;
}

.nav-item::before {
  content: '';
  position: absolute;
  left: 0;
  top: 50%;
  transform: translateY(-50%);
  width: 3px;
  height: 0;
  border-radius: 0 3px 3px 0;
  transition: height 0.35s cubic-bezier(0.4, 0, 0.2, 1);
}

.nav-item:hover {
  transform: translateX(4px);
}

.nav-item:hover::before {
  height: 50%;
}

.nav-item.active {
  transform: translateX(4px);
}

.nav-item.active::before {
  height: 70%;
}

.nav-glow {
  position: absolute;
  inset: -2px;
  border-radius: 16px;
  opacity: 0;
  animation: glowPulse 3s ease-in-out infinite;
  filter: blur(8px);
}

.nav-item.active .nav-glow {
  opacity: 1;
}

@keyframes glowPulse {
  0%, 100% { opacity: 0.4; transform: scale(1); }
  50% { opacity: 0.8; transform: scale(1.02); }
}

.nav-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  flex-shrink: 0;
  border-radius: 10px;
  transition: all 0.35s cubic-bezier(0.4, 0, 0.2, 1);
}

.nav-item.active .nav-icon {
  transform: scale(1.1);
}

.nav-text {
  font-size: 14px;
  font-weight: 500;
  white-space: nowrap;
  position: relative;
}

.nav-item.active .nav-text {
  font-weight: 600;
}

/* 侧边栏底部基础结构 */
.sidebar-footer {
  padding: 16px;
}

.collapse-btn {
  width: 100%;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.3s ease;
}

/* ========== 主内容区基础结构 ========== */
.main {
  flex: 1;
  margin-left: 250px;
  min-height: 100vh;
  transition: margin-left 0.3s ease;
}

.main.sidebar-collapsed {
  margin-left: 72px;
}

/* 顶部栏基础结构 */
.header {
  height: 72px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 32px;
  position: sticky;
  top: 0;
  z-index: 50;
}

.page-title {
  font-size: 20px;
  font-weight: 600;
  margin: 0;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

/* 内容区 */
.content {
  padding: 28px 32px;
}

/* 页面切换动画 */
.page-fade-enter-active,
.page-fade-leave-active {
  transition: opacity 0.3s ease, transform 0.3s ease;
}

.page-fade-enter-from {
  opacity: 0;
  transform: translateY(12px);
}

.page-fade-leave-to {
  opacity: 0;
  transform: translateY(-12px);
}
</style>