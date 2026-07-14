<template>
  <div class="home">
    <!-- 顶部 Hero -->
    <div class="hero-section">
      <div class="hero-bg-pattern"></div>
      <div class="hero-content">
        <div class="hero-left">
          <div class="hero-badge">
            <span class="badge-dot"></span>
            <span>AI-POWERED</span>
          </div>
          <h1 class="hero-title">
            智能会议助手
            <span class="title-highlight">.</span>
          </h1>
          <p class="hero-subtitle">上传会议录音，AI 自动生成结构化会议纪要，提升团队协作效率</p>
          <div class="feature-tags">
            <div class="feature-tag" v-for="(tag, i) in features" :key="i">
              <el-icon><component :is="tag.icon" /></el-icon>
              <span>{{ tag.text }}</span>
            </div>
          </div>
        </div>
        <div class="hero-right">
          <div class="hero-visual">
            <div class="visual-ring ring-1"></div>
            <div class="visual-ring ring-2"></div>
            <div class="visual-ring ring-3"></div>
            <div class="visual-center">
              <el-icon :size="40"><Microphone /></el-icon>
            </div>
            <div class="visual-orb orb-1"></div>
            <div class="visual-orb orb-2"></div>
            <div class="visual-orb orb-3"></div>
          </div>
        </div>
      </div>
    </div>

    <!-- 主要内容 -->
    <div class="main-content">
      <!-- 上传区域 -->
      <div class="upload-section">
        <div class="section-label">开始使用</div>
        <div class="section-header">
          <h3>上传会议录音</h3>
          <p>支持 MP3、WAV、M4A 格式，最长60分钟</p>
        </div>

        <div class="upload-area" :class="{ 'has-file': selectedFile }">
          <div v-if="!selectedFile" class="upload-placeholder">
            <div class="upload-icon-wrapper">
              <div class="upload-icon-circle">
                <el-icon :size="28"><UploadFilled /></el-icon>
              </div>
            </div>
            <p class="upload-title">拖拽文件到此处</p>
            <p class="upload-subtitle">或点击下方按钮选择文件</p>
            <div class="upload-action">
              <el-upload
                ref="uploadRef"
                :auto-upload="false"
                :on-change="handleFileChange"
                :limit="1"
                accept=".mp3,.wav,.m4a"
                :show-file-list="false"
              >
                <el-button type="primary" size="large" class="upload-btn">
                  <el-icon><FolderOpened /></el-icon>
                  选择文件
                </el-button>
              </el-upload>
            </div>
          </div>

          <div v-else class="file-preview">
            <div class="file-card">
              <div class="file-card-icon">
                <el-icon :size="20"><VideoCamera /></el-icon>
              </div>
              <div class="file-card-info">
                <span class="file-card-name">{{ selectedFile.name }}</span>
                <span class="file-card-size">{{ formatFileSize(selectedFile.size) }}</span>
              </div>
              <el-button class="file-card-remove" circle @click="clearFile">
                <el-icon><Close /></el-icon>
              </el-button>
            </div>
            <el-button
              type="primary"
              size="large"
              :loading="processing"
              @click="processAudio"
              class="process-btn"
            >
              <el-icon v-if="!processing"><VideoPlay /></el-icon>
              {{ processing ? 'AI 分析中...' : '开始智能分析' }}
            </el-button>
          </div>
        </div>
      </div>

      <!-- 处理进度 -->
      <div v-if="processing" class="progress-section">
        <div class="progress-content">
          <div class="progress-indicator">
            <div class="progress-pulse"></div>
            <el-icon class="progress-icon"><Loading /></el-icon>
          </div>
          <div class="progress-info">
            <span class="progress-title">{{ progressText }}</span>
            <el-progress
              :percentage="uploadProgress"
              :stroke-width="4"
              :show-text="false"
              color="var(--brand-primary)"
            />
          </div>
        </div>
      </div>

      <!-- 结果展示 -->
      <div v-if="result" class="results-section">
        <!-- 概览卡片 -->
        <div class="stats-grid">
          <div class="stat-card">
            <div class="stat-icon" style="--card-color: #1E40AF;">
              <el-icon><Clock /></el-icon>
            </div>
            <div class="stat-body">
              <span class="stat-value">{{ ((result.duration || 0) / 60).toFixed(1) || '0.0' }}<small>分钟</small></span>
              <span class="stat-label">会议时长</span>
            </div>
          </div>
          <div class="stat-card">
            <div class="stat-icon" style="--card-color: #3B82F6;">
              <el-icon><UserFilled /></el-icon>
            </div>
            <div class="stat-body">
              <span class="stat-value">{{ (result.attendees && result.attendees.length > 0) ? result.attendees.length : '未知' }}<small>人</small></span>
              <span class="stat-label">参会人数</span>
            </div>
          </div>
          <div class="stat-card">
            <div class="stat-icon" style="--card-color: #0EA5E9;">
              <el-icon><Tickets /></el-icon>
            </div>
            <div class="stat-body">
              <span class="stat-value">{{ actionItems.length }}<small>项</small></span>
              <span class="stat-label">待办任务</span>
            </div>
          </div>
          <div class="stat-card">
            <div class="stat-icon" style="--card-color: #06B6D4;">
              <el-icon><TrendCharts /></el-icon>
            </div>
            <div class="stat-body">
              <span class="stat-value">{{ efficiencyScore.overall || 0 }}<small>分</small></span>
              <span class="stat-label">效率评分</span>
            </div>
          </div>
        </div>

        <!-- 主内容区 -->
        <div class="content-layout">
          <div class="content-primary">
            <!-- 多维度摘要（大模型生成） -->
            <div class="panel summary-panel">
              <div class="panel-header">
                <div class="panel-title">
                  <el-icon><Notebook /></el-icon>
                  <span>多维度摘要</span>
                </div>
              </div>
              <el-tabs v-model="activeTab" class="elegant-tabs">
                <el-tab-pane name="executive">
                  <template #label>
                    <span class="tab-item">
                      <el-icon><StarFilled /></el-icon>
                      老板视角
                    </span>
                  </template>
                  <div class="markdown-content" v-html="renderedExecutive"></div>
                </el-tab-pane>
                <el-tab-pane name="executor">
                  <template #label>
                    <span class="tab-item">
                      <el-icon><User /></el-icon>
                      执行者视角
                    </span>
                  </template>
                  <div class="markdown-content" v-html="renderedExecutor"></div>
                </el-tab-pane>
                <el-tab-pane name="recorder">
                  <template #label>
                    <span class="tab-item">
                      <el-icon><Edit /></el-icon>
                      记录员视角
                    </span>
                  </template>
                  <div class="markdown-content" v-html="renderedRecorder"></div>
                </el-tab-pane>
              </el-tabs>
            </div>

            <!-- 效率评分 -->
            <div class="panel score-panel">
              <div class="panel-header">
                <div class="panel-title">
                  <el-icon><TrendCharts /></el-icon>
                  <span>效率评估</span>
                </div>
                <el-tag :type="scoreLevel.type" size="small" effect="plain" round>
                  {{ scoreLevel.text }}
                </el-tag>
              </div>

              <div class="score-layout">
                <div class="score-gauge">
                  <svg viewBox="0 0 140 140" class="gauge-svg">
                    <circle cx="70" cy="70" r="60" fill="none" stroke="#F1F5F9" stroke-width="10"/>
                    <circle
                      cx="70" cy="70" r="60" fill="none"
                      :stroke="scoreColor" stroke-width="10"
                      stroke-linecap="round"
                      :stroke-dasharray="2 * Math.PI * 60"
                      :stroke-dashoffset="(2 * Math.PI * 60) - (efficiencyScore.overall / 100 * 2 * Math.PI * 60)"
                      transform="rotate(-90 70 70)"
                      class="gauge-fill"
                    />
                  </svg>
                  <div class="gauge-value">
                    <span class="gauge-number">{{ efficiencyScore.overall || 0 }}</span>
                    <span class="gauge-unit">分</span>
                  </div>
                </div>

                <div class="score-metrics">
                  <div class="metric-item">
                    <div class="metric-top">
                      <span>决策效率</span>
                      <span class="metric-pct">{{ efficiencyScore.decision_rate || 0 }}%</span>
                    </div>
                    <div class="metric-bar">
                      <div class="metric-fill" :style="{ width: (efficiencyScore.decision_rate || 0) + '%', background: '#3B82F6' }"></div>
                    </div>
                  </div>
                  <div class="metric-item">
                    <div class="metric-top">
                      <span>任务明确率</span>
                      <span class="metric-pct">{{ efficiencyScore.task_clear_rate || 0 }}%</span>
                    </div>
                    <div class="metric-bar">
                      <div class="metric-fill" :style="{ width: (efficiencyScore.task_clear_rate || 0) + '%', background: '#10B981' }"></div>
                    </div>
                  </div>
                  <div class="metric-item">
                    <div class="metric-top">
                      <span>发言多样性</span>
                      <span class="metric-pct">{{ efficiencyScore.speaker_diversity || 0 }}%</span>
                    </div>
                    <div class="metric-bar">
                      <div class="metric-fill" :style="{ width: (efficiencyScore.speaker_diversity || 0) + '%', background: '#F59E0B' }"></div>
                    </div>
                  </div>
                </div>
              </div>

              <div v-if="efficiencyScore.suggestions?.length" class="suggestions">
                <div class="suggestions-title">
                  <el-icon><InfoFilled /></el-icon>
                  <span>改进建议</span>
                </div>
                <ul>
                  <li v-for="s in efficiencyScore.suggestions" :key="s">{{ s }}</li>
                </ul>
              </div>
            </div>
          </div>

          <div class="content-secondary">
            <!-- 待办任务（辅助显示） -->
            <div class="panel" v-if="actionItems?.length">
              <div class="panel-header">
                <div class="panel-title">
                  <el-icon><List /></el-icon>
                  <span>待办任务</span>
                </div>
                <span class="panel-badge">{{ actionItems.length }}</span>
              </div>
              <div class="task-list">
                <div v-for="(item, index) in actionItems" :key="index" class="task-item">
                  <span class="task-dot" :class="'dot-' + (item.priority === '高' ? '高' : item.priority === '中' ? '中' : '低')"></span>
                  <div class="task-body">
                    <span class="task-text">{{ item.task }}</span>
                    <div class="task-footer">
                      <span class="task-person" v-if="item.assignee">
                        <el-icon><User /></el-icon>{{ item.assignee }}
                      </span>
                      <span class="task-badge" :class="'badge-' + (item.priority === '高' ? '高' : item.priority === '中' ? '中' : '低')">
                        {{ item.priority }}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <!-- 会议决策（辅助显示） -->
            <div class="panel" v-if="decisions?.length">
              <div class="panel-header">
                <div class="panel-title">
                  <el-icon><Check /></el-icon>
                  <span>会议决策</span>
                </div>
                <span class="panel-badge">{{ decisions.length }}</span>
              </div>
              <div class="decision-list">
                <div v-for="(d, i) in decisions" :key="i" class="decision-item">
                  <span class="decision-bullet">—</span>
                  <span>{{ d.content || d }}</span>
                </div>
              </div>
            </div>

            <!-- 快速操作 -->
            <div class="panel">
              <div class="panel-header">
                <div class="panel-title">
                  <el-icon><Setting /></el-icon>
                  <span>快速操作</span>
                </div>
              </div>
              <div class="action-list">
                <button class="action-btn" @click="copyTranscript">
                  <el-icon><CopyDocument /></el-icon>
                  <span>复制全文</span>
                </button>
              </div>
            </div>
          </div>
        </div>

        <!-- 底部功能区 -->
        <div class="tools-grid">
          <ExportPanel :minutes="result" />
          <TranslatePanel :transcript="transcript" />
          <AuditPanel :transcript="transcript" />
          <ChatAssistant :transcript="transcript" :minutes="result" />
        </div>

        <!-- 完整转录 -->
        <div class="panel transcript-panel">
          <div class="panel-header">
            <div class="panel-title">
              <el-icon><Document /></el-icon>
              <span>完整会议记录</span>
            </div>
            <el-button text size="small" class="copy-btn" @click="copyTranscript">
              <el-icon><CopyDocument /></el-icon>
            </el-button>
          </div>
          <div class="transcript-content">{{ transcript }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { marked } from 'marked'
import { uploadAudio } from '@/api/meeting'
import ExportPanel from '@/components/ExportPanel.vue'
import TranslatePanel from '@/components/TranslatePanel.vue'
import AuditPanel from '@/components/AuditPanel.vue'
import ChatAssistant from '@/components/ChatAssistant.vue'
import {
  UploadFilled, VideoPlay, Close, CopyDocument, Check,
  Microphone, FolderOpened, VideoCamera, TrendCharts,
  Clock, UserFilled, Tickets, Notebook, StarFilled,
  User, Edit, Document, Loading, InfoFilled, List,
  Setting, Download, ChatLineSquare, Lock, ChatDotRound
} from '@element-plus/icons-vue'

// 特性列表
const features = [
  { icon: 'Microphone', text: '语音转写' },
  { icon: 'UserFilled', text: '声纹识别' },
  { icon: 'Notebook', text: '多维度摘要' },
  { icon: 'TrendCharts', text: '效率评分' },
  { icon: 'ChatLineSquare', text: '多语种翻译' },
  { icon: 'Lock', text: '安全审计' },
  { icon: 'ChatDotRound', text: 'AI问答' },
]

const uploadRef = ref(null)
const selectedFile = ref(null)
const processing = ref(false)
const uploadProgress = ref(0)
const progressText = ref('准备上传...')
const result = ref(null)
const activeTab = ref('executive')

// ========== 本地存储持久化 ==========
const SAVE_KEY = 'meeting_result'

const saveResultToStorage = (data) => {
  if (data) {
    localStorage.setItem(SAVE_KEY, JSON.stringify(data))
    console.log('✅ 结果已保存到本地')
  }
}

const restoreResultFromStorage = () => {
  const saved = localStorage.getItem(SAVE_KEY)
  if (saved) {
    try {
      result.value = JSON.parse(saved)
      console.log('✅ 已从本地恢复会议结果')
      return true
    } catch (e) {
      console.error('恢复失败:', e)
    }
  }
  return false
}

const clearSavedResult = () => {
  localStorage.removeItem(SAVE_KEY)
}

const transcript = computed(() => result.value?.transcript || '')
const actionItems = computed(() => {
  let items = result.value?.action_items || []

  // 如果action_items为空，从多维度摘要中提取
  if (!items || items.length === 0) {
    const executor = result.value?.multi_dimension_summary?.executor || ''
    const taskLines = executor.split('\n').filter(line => line.includes('|'))
    if (taskLines.length > 2) {
      items = taskLines.slice(2).map(line => {
        const parts = line.split('|').map(p => p.trim())
        if (parts.length >= 4) {
          return { task: parts[1], assignee: parts[2], priority: parts[3], status: '待处理' }
        }
        return null
      }).filter(Boolean)
    }
  }

  return items.map(item => {
    if (typeof item === 'string') {
      return { task: item, assignee: '', priority: '中', status: '待处理' }
    }
    return { status: '待处理', ...item }
  })
})
const decisions = computed(() => {
  let decs = result.value?.decisions || []

  // 如果decisions为空，从多维度摘要中提取
  if (!decs || decs.length === 0) {
    const executive = result.value?.multi_dimension_summary?.executive || ''
    const decisionMatches = executive.match(/[0-9]+\.\s*([^\n]+)/g) || []
    decs = decisionMatches.map(m => m.replace(/^[0-9]+\.\s*/, ''))
  }

  return decs.map(d => {
    if (typeof d === 'string') {
      return { content: d, consensus: true }
    }
    return { consensus: true, ...d }
  })
})
const efficiencyScore = computed(() => result.value?.efficiency_score || {})
const multiSummary = computed(() => result.value?.multi_dimension_summary || {})

// 大模型生成的摘要内容
const renderedExecutive = computed(() => {
  const content = multiSummary.value.executive || '暂无内容'
  return marked(content)
})
const renderedExecutor = computed(() => {
  const content = multiSummary.value.executor || '暂无内容'
  return marked(content)
})
const renderedRecorder = computed(() => {
  const content = multiSummary.value.recorder || '暂无内容'
  return marked(content)
})

const scoreLevel = computed(() => {
  const score = efficiencyScore.value.overall || 0
  if (score >= 80) return { type: 'success', text: '优秀' }
  if (score >= 60) return { type: '', text: '良好' }
  if (score >= 40) return { type: 'warning', text: '一般' }
  return { type: 'danger', text: '待改进' }
})

const scoreColor = computed(() => {
  const score = efficiencyScore.value.overall || 0
  if (score >= 80) return '#10B981'
  if (score >= 60) return '#3B82F6'
  if (score >= 40) return '#F59E0B'
  return '#EF4444'
})

const handleFileChange = (file) => {
  selectedFile.value = file.raw
  result.value = null
  clearSavedResult()
}

const clearFile = () => {
  selectedFile.value = null
  uploadRef.value?.clearFiles()
  result.value = null
  processing.value = false
  uploadProgress.value = 0
  clearSavedResult()
}

const formatFileSize = (bytes) => {
  if (!bytes) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

const processAudio = async () => {
  if (!selectedFile.value) {
    ElMessage.warning('请先选择音频文件')
    return
  }
  processing.value = true
  uploadProgress.value = 0
  result.value = null
  progressText.value = '正在上传文件...'
  try {
    const response = await uploadAudio(selectedFile.value, (progressEvent) => {
      const percent = Math.round((progressEvent.loaded * 100) / progressEvent.total)
      uploadProgress.value = percent
      progressText.value = percent < 100 ? `上传中 ${percent}%` : 'AI 分析转写中...'
    })
    if (response.success) {
      result.value = response.data
      saveResultToStorage(response.data)
      uploadProgress.value = 100
      progressText.value = '处理完成'
      ElMessage.success('会议纪要生成成功！')
    } else {
      ElMessage.error(response.message || '处理失败')
    }
  } catch (error) {
    console.error(error)
    ElMessage.error(error.response?.data?.detail || '网络错误')
  } finally {
    processing.value = false
  }
}

const copyTranscript = () => {
  navigator.clipboard.writeText(transcript.value)
  ElMessage.success('已复制到剪贴板')
}

// ========== 页面加载时恢复状态 ==========
onMounted(() => {
  restoreResultFromStorage()
})

// 监听结果变化，自动保存
watch(result, (newVal) => {
  if (newVal) {
    saveResultToStorage(newVal)
  }
}, { deep: true })
</script>

<style scoped>
/* ============= CSS 变量 - 暗色模式 ============= */
.home {
  --brand-primary: #a855f7;
  --brand-secondary: #ec4899;
  --brand-accent: #06b6d4;
  --bg-page: transparent;
  --bg-surface: rgba(26, 26, 46, 0.6);
  --bg-card: rgba(30, 30, 40, 0.8);
  --text-primary: #f1f1f1;
  --text-secondary: #94a3b8;
  --text-tertiary: #64748b;
  --border-subtle: rgba(168, 85, 247, 0.15);
  --border-default: rgba(168, 85, 247, 0.3);
  --shadow-sm: 0 1px 2px rgba(0,0,0,0.1);
  --shadow-md: 0 8px 32px rgba(0,0,0,0.2);
  --shadow-glow: 0 0 40px rgba(168, 85, 247, 0.15);
  --radius-sm: 10px;
  --radius-md: 16px;
  --radius-lg: 24px;

  background: var(--bg-page);
  min-height: 100vh;
  font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', sans-serif;
  -webkit-font-smoothing: antialiased;
}

/* ============= Hero - 暗色模式 ============= */
.dark .hero-section {
  background: linear-gradient(160deg, rgba(15, 15, 18, 0.9) 0%, rgba(26, 26, 46, 0.8) 40%, rgba(22, 33, 62, 0.7) 100%);
  padding: 60px 40px 80px;
  position: relative;
  overflow: hidden;
  border-radius: 0 0 32px 32px;
  margin: -12px -24px 24px;
  backdrop-filter: blur(12px);
}

/* ========== 亮色模式 ========== */
.light .home {
  --brand-primary: #1e40af;
  --brand-secondary: #3b82f6;
  --brand-accent: #06b6d4;
  --brand-success: #10b981;
  --bg-surface: rgba(255, 255, 255, 0.95);
  --bg-card: rgba(255, 255, 255, 0.98);
  --text-primary: #0f172a;
  --text-secondary: #475569;
  --text-tertiary: #64748b;
  --border-subtle: rgba(59, 130, 246, 0.08);
  --border-default: rgba(59, 130, 246, 0.15);
  --shadow-sm: 0 1px 2px rgba(0,0,0,0.03);
  --shadow-md: 0 4px 24px rgba(0,0,0,0.06);
  --shadow-glow: 0 0 35px rgba(59, 130, 246, 0.12);
}

.light .hero-section {
  background: linear-gradient(160deg, rgba(255, 255, 255, 0.98) 0%, rgba(240, 249, 255, 0.95) 30%, rgba(208, 250, 229, 0.9) 60%, rgba(250, 245, 255, 0.85) 100%);
  box-shadow: 0 8px 40px rgba(59, 130, 246, 0.08);
}

.light .hero-title {
  color: #0f172a;
}

.light .title-highlight {
  background: linear-gradient(135deg, #1e40af 0%, #3b82f6 30%, #06b6d4 60%, #10b981 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  text-shadow: 0 0 30px rgba(59, 130, 246, 0.2);
}

.light .hero-subtitle {
  color: #475569;
}

.light .hero-badge {
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.1) 0%, rgba(6, 182, 212, 0.08) 100%);
  border-color: rgba(59, 130, 246, 0.15);
  color: #334155;
  box-shadow: 0 2px 10px rgba(59, 130, 246, 0.08);
}

.light .badge-dot {
  background: linear-gradient(135deg, #1e40af 0%, #3b82f6 50%, #06b6d4 100%);
  box-shadow: 0 0 15px rgba(59, 130, 246, 0.5);
}

.hero-bg-pattern {
  position: absolute;
  inset: 0;
  background-image:
    radial-gradient(circle at 20% 80%, rgba(168, 85, 247, 0.1) 0%, transparent 50%),
    radial-gradient(circle at 80% 20%, rgba(236, 72, 153, 0.08) 0%, transparent 50%),
    radial-gradient(circle at 50% 50%, rgba(6, 182, 212, 0.05) 0%, transparent 70%);
  animation: bgFloat 20s ease-in-out infinite;
}

@keyframes bgFloat {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.1); }
}

.hero-content {
  max-width: 1200px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 60px;
  align-items: center;
  position: relative;
  z-index: 1;
}

.hero-badge {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  color: rgba(255, 255, 255, 0.8);
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 2px;
  margin-bottom: 28px;
  padding: 8px 16px;
  background: rgba(168, 85, 247, 0.15);
  border-radius: 100px;
  border: 1px solid rgba(168, 85, 247, 0.3);
}

.badge-dot {
  width: 8px;
  height: 8px;
  background: linear-gradient(135deg, #a855f7 0%, #ec4899 100%);
  border-radius: 50%;
  animation: badgePulse 2s ease-in-out infinite;
  box-shadow: 0 0 12px rgba(168, 85, 247, 0.6);
}

@keyframes badgePulse {
  0%, 100% { opacity: 1; box-shadow: 0 0 12px rgba(168, 85, 247, 0.6); }
  50% { opacity: 0.5; box-shadow: 0 0 24px rgba(168, 85, 247, 0.8); }
}

.hero-title {
  font-size: clamp(36px, 5vw, 56px);
  font-weight: 700;
  color: #fff;
  line-height: 1.15;
  margin: 0 0 20px;
  letter-spacing: -0.02em;
}

.title-highlight {
  background: linear-gradient(135deg, #a855f7 0%, #ec4899 50%, #06b6d4 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.hero-subtitle {
  font-size: 17px;
  color: rgba(255, 255, 255, 0.7);
  line-height: 1.7;
  margin: 0 0 40px;
  max-width: 480px;
}

.feature-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.feature-tag {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 18px;
  background: rgba(255,255,255,0.08);
  border: 1px solid rgba(255,255,255,0.1);
  border-radius: 100px;
  color: rgba(255,255,255,0.85);
  font-size: 13px;
  backdrop-filter: blur(20px);
  transition: all 0.25s;
}

.feature-tag:hover {
  background: rgba(255,255,255,0.14);
  border-color: rgba(255,255,255,0.2);
}

/* 亮色模式 - 功能标签 */
.light .feature-tag {
  background: rgba(255, 255, 255, 0.85);
  border: 1px solid rgba(59, 130, 246, 0.12);
  color: #475569;
  box-shadow: 0 2px 8px rgba(59, 130, 246, 0.06);
}

.light .feature-tag:hover {
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.08) 0%, rgba(6, 182, 212, 0.06) 100%);
  border-color: rgba(59, 130, 246, 0.25);
  box-shadow: 0 4px 16px rgba(59, 130, 246, 0.12);
  transform: translateY(-1px);
}

/* Hero Visual */
.hero-visual {
  position: relative;
  width: 100%;
  height: 400px;
}

.visual-ring {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  border-radius: 50%;
  border: 1px solid rgba(255,255,255,0.12);
}

.ring-1 { width: 280px; height: 280px; }
.ring-2 { width: 200px; height: 200px; border-color: rgba(255,255,255,0.18); }
.ring-3 { width: 120px; height: 120px; border-color: rgba(255,255,255,0.25); }

.visual-center {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 80px;
  height: 80px;
  background: linear-gradient(135deg, rgba(30, 64, 175, 0.45) 0%, rgba(59, 130, 246, 0.4) 50%, rgba(6, 182, 212, 0.35) 100%);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  backdrop-filter: blur(10px);
  box-shadow:
    0 0 40px rgba(59, 130, 246, 0.5),
    0 0 80px rgba(6, 182, 212, 0.3),
    inset 0 0 30px rgba(255, 255, 255, 0.2);
}

.visual-orb {
  position: absolute;
  border-radius: 50%;
  background: rgba(255,255,255,0.06);
  animation: orbFloat 6s ease-in-out infinite;
}

/* 亮色模式 - Hero视觉效果 */
.light .visual-ring {
  border-color: rgba(59, 130, 246, 0.1);
}

.light .ring-1 { border-color: rgba(59, 130, 246, 0.08); }
.light .ring-2 { border-color: rgba(59, 130, 246, 0.12); }
.light .ring-3 { border-color: rgba(59, 130, 246, 0.18); }

.light .visual-center {
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.15) 0%, rgba(6, 182, 212, 0.12) 100%);
  color: #3b82f6;
  box-shadow:
    0 0 30px rgba(59, 130, 246, 0.2),
    inset 0 0 20px rgba(59, 130, 246, 0.1);
}

.light .visual-orb {
  background: rgba(59, 130, 246, 0.12);
}

.light .orb-1 { background: rgba(59, 130, 246, 0.15); }
.light .orb-2 { background: rgba(6, 182, 212, 0.12); }
.light .orb-3 { background: rgba(16, 185, 129, 0.1); }

.orb-1 { width: 12px; height: 12px; top: 25%; left: 30%; animation-delay: 0s; }
.orb-2 { width: 8px; height: 8px; top: 60%; left: 65%; animation-delay: 2s; }
.orb-3 { width: 16px; height: 16px; top: 35%; left: 75%; animation-delay: 4s; }

@keyframes orbFloat {
  0%, 100% { transform: translate(0, 0); }
  33% { transform: translate(10px, -10px); }
  66% { transform: translate(-5px, 5px); }
}

/* ============= Main Content ============= */
.main-content {
  max-width: 1200px;
  margin: -40px auto 60px;
  padding: 0 32px;
  position: relative;
  z-index: 2;
}

/* ============= Upload ============= */
.upload-section {
  background: var(--bg-surface);
  border-radius: var(--radius-lg);
  padding: 40px;
  box-shadow: var(--shadow-md);
  margin-bottom: 24px;
  border: 1px solid var(--border-subtle);
}

.section-label {
  font-size: 11px;
  font-weight: 700;
  color: var(--brand-primary);
  text-transform: uppercase;
  letter-spacing: 1.5px;
  margin-bottom: 12px;
}

.section-header {
  margin-bottom: 32px;
}

.section-header h3 {
  font-size: 24px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 6px;
  letter-spacing: -0.01em;
}

.section-header p {
  color: var(--text-secondary);
  margin: 0;
  font-size: 15px;
}

/* 暗色模式 */
.dark .upload-area {
  border: 2px dashed rgba(168, 85, 247, 0.3);
  border-radius: var(--radius-lg);
  padding: 56px 24px;
  text-align: center;
  transition: all 0.3s ease;
  background: rgba(30, 30, 40, 0.5);
  backdrop-filter: blur(12px);
}

.dark .upload-area:hover {
  border-color: rgba(168, 85, 247, 0.6);
  background: rgba(168, 85, 247, 0.08);
  box-shadow: 0 0 30px rgba(168, 85, 247, 0.2);
}

.dark .upload-area.has-file {
  border-style: solid;
  border-color: rgba(168, 85, 247, 0.5);
  background: rgba(168, 85, 247, 0.1);
  padding: 28px;
  box-shadow: 0 0 40px rgba(168, 85, 247, 0.15);
}

/* ========== 亮色模式 - 上传区域 ========== */
.light .upload-area {
  border-color: rgba(59, 130, 246, 0.15);
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(12px);
}

.light .upload-area:hover {
  border-color: rgba(59, 130, 246, 0.4);
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.06) 0%, rgba(6, 182, 212, 0.04) 100%);
  box-shadow:
    0 0 35px rgba(59, 130, 246, 0.12),
    inset 0 0 20px rgba(59, 130, 246, 0.03);
}

.light .upload-area.has-file {
  border-color: rgba(59, 130, 246, 0.35);
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.1) 0%, rgba(6, 182, 212, 0.06) 100%);
  box-shadow:
    0 0 40px rgba(59, 130, 246, 0.12),
    inset 0 0 30px rgba(59, 130, 246, 0.05);
}

.light .upload-icon-circle {
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.18) 0%, rgba(6, 182, 212, 0.15) 50%, rgba(16, 185, 129, 0.12) 100%);
  color: #1e40af;
  box-shadow:
    0 0 20px rgba(59, 130, 246, 0.25),
    inset 0 0 15px rgba(59, 130, 246, 0.1);
}

.light .upload-title {
  color: #0f172a;
}

.light .upload-subtitle {
  color: #475569;
}

.light .file-card-name {
  color: #0f172a;
}

.light .file-card-size {
  color: #64748b;
}

.light .file-card-remove {
  color: #64748b;
}

.light .file-card-remove:hover {
  color: #dc2626;
  background: rgba(220, 38, 38, 0.08);
}

.light .file-card-icon {
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.18) 0%, rgba(6, 182, 212, 0.15) 100%);
  color: #3b82f6;
  box-shadow: 0 0 12px rgba(59, 130, 246, 0.15);
}

.light .file-card {
  background: rgba(255, 255, 255, 0.98);
  border-color: rgba(59, 130, 246, 0.12);
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.06);
}

.upload-icon-circle {
  width: 80px;
  height: 80px;
  background: linear-gradient(135deg, rgba(30, 64, 175, 0.5) 0%, rgba(59, 130, 246, 0.45) 50%, rgba(6, 182, 212, 0.4) 100%);
  border-radius: 50%;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  margin-bottom: 24px;
  box-shadow:
    0 0 30px rgba(59, 130, 246, 0.5),
    0 0 60px rgba(6, 182, 212, 0.3),
    inset 0 0 25px rgba(255, 255, 255, 0.25);
  transition: all 0.3s ease;
}

.upload-area:hover .upload-icon-circle {
  transform: scale(1.1);
  box-shadow:
    0 0 40px rgba(59, 130, 246, 0.6),
    0 0 80px rgba(6, 182, 212, 0.4),
    inset 0 0 30px rgba(255, 255, 255, 0.3);
}

.upload-title {
  font-size: 17px;
  font-weight: 600;
  color: #f1f1f1;
  margin: 0 0 6px;
}

.upload-subtitle {
  font-size: 14px;
  color: var(--text-tertiary);
  margin: 0 0 28px;
}

.upload-btn {
  padding: 14px 32px;
  font-size: 15px;
  font-weight: 500;
  border-radius: 100px;
  letter-spacing: -0.01em;
}

.file-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 16px;
  background: rgba(30, 30, 40, 0.8);
  border-radius: var(--radius-sm);
  margin-bottom: 20px;
  border: 1px solid var(--border-default);
}

.file-card-icon {
  width: 48px;
  height: 48px;
  background: linear-gradient(135deg, rgba(168, 85, 247, 0.2) 0%, rgba(236, 72, 153, 0.2) 100%);
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #a855f7;
  flex-shrink: 0;
  box-shadow: 0 0 15px rgba(168, 85, 247, 0.2);
}

.file-card-info {
  flex: 1;
  min-width: 0;
}

.file-card-name {
  display: block;
  font-weight: 600;
  font-size: 14px;
  color: #f1f1f1;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.file-card-size {
  font-size: 12px;
  color: #94a3b8;
}

.file-card-remove {
  flex-shrink: 0;
  color: #94a3b8;
}

.process-btn {
  width: 100%;
  padding: 16px;
  font-size: 15px;
  font-weight: 600;
  border-radius: 100px;
  background: linear-gradient(135deg, #a855f7 0%, #ec4899 100%);
  border: none;
  color: #fff;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(168, 85, 247, 0.4);
}

.process-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 25px rgba(168, 85, 247, 0.5);
}

.process-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

/* ========== 亮色模式 - 按钮 ========== */
.light .process-btn {
  background: linear-gradient(135deg, #1e40af 0%, #3b82f6 40%, #06b6d4 80%, #10b981 100%);
  box-shadow:
    0 4px 16px rgba(59, 130, 246, 0.35),
    0 0 20px rgba(6, 182, 212, 0.2);
}

.light .process-btn:hover:not(:disabled) {
  box-shadow:
    0 6px 24px rgba(59, 130, 246, 0.45),
    0 0 30px rgba(6, 182, 212, 0.25);
}

/* ============= Progress ============= */

/* 暗色模式 */
.dark .progress-section {
  background: rgba(30, 30, 40, 0.7);
  backdrop-filter: blur(12px);
  border-radius: var(--radius-lg);
  padding: 24px 28px;
  box-shadow: 0 8px 32px rgba(0,0,0,0.2), 0 0 40px rgba(168, 85, 247, 0.1);
  margin-bottom: 24px;
  border: 1px solid rgba(168, 85, 247, 0.2);
}

/* ========== 亮色模式 - 进度和面板 ========== */
.light .progress-section {
  background: rgba(255, 255, 255, 0.92);
  backdrop-filter: blur(16px);
  box-shadow:
    0 4px 20px rgba(59, 130, 246, 0.06),
    inset 0 1px 0 rgba(255, 255, 255, 0.9);
  border: 1px solid rgba(59, 130, 246, 0.08);
}

.light .panel {
  background: rgba(255, 255, 255, 0.98);
  backdrop-filter: blur(16px);
  border-radius: var(--radius-lg);
  padding: 28px;
  box-shadow:
    0 4px 20px rgba(59, 130, 246, 0.05),
    inset 0 1px 0 rgba(255, 255, 255, 0.9);
  border: 1px solid rgba(59, 130, 246, 0.08);
  position: relative;
  overflow: hidden;
}

.light .panel::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 1px;
  background: linear-gradient(90deg, transparent 0%, rgba(59, 130, 246, 0.25) 30%, rgba(6, 182, 212, 0.2) 50%, rgba(16, 185, 129, 0.15) 70%, transparent 100%);
}

.light .stat-card {
  background: rgba(255, 255, 255, 0.95);
  box-shadow:
    0 4px 15px rgba(59, 130, 246, 0.05),
    inset 0 1px 0 rgba(255, 255, 255, 0.8);
  border: 1px solid rgba(59, 130, 246, 0.08);
}

.light .stat-card:hover {
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.08);
}

.light .stat-value {
  color: #0f172a;
}

.light .stat-label {
  color: #64748b;
}

.light .section-header h3 {
  color: #0f172a;
}

.light .section-header p {
  color: #64748b;
}

.light .markdown-content {
  color: #334155;
}

.light .elegant-tabs :deep(.el-tabs__item) {
  color: #64748b;
}

.light .elegant-tabs :deep(.el-tabs__item:hover) {
  background: rgba(59, 130, 246, 0.08);
  color: #334155;
}

.light .elegant-tabs :deep(.el-tabs__item.is-active) {
  background: rgba(59, 130, 246, 0.12);
  color: #1e40af;
  box-shadow: 0 0 15px rgba(59, 130, 246, 0.15);
}

.light .panel-badge {
  background: rgba(59, 130, 246, 0.1);
}

.light .metric-bar {
  background: rgba(59, 130, 246, 0.15);
}

.light .suggestions {
  background: rgba(59, 130, 246, 0.06);
}

.light .task-item:hover {
  background: rgba(59, 130, 246, 0.08);
}

.light .action-btn {
  background: rgba(255, 255, 255, 0.95);
}

.light .transcript-content {
  background: rgba(255, 255, 255, 0.9);
}

.progress-content {
  display: flex;
  align-items: center;
  gap: 20px;
}

.progress-indicator {
  position: relative;
  width: 40px;
  height: 40px;
  flex-shrink: 0;
}

.progress-pulse {
  position: absolute;
  inset: -4px;
  border-radius: 50%;
  border: 2px solid var(--brand-primary);
  opacity: 0.2;
  animation: pulse 2s ease-out infinite;
}

@keyframes pulse {
  0% { transform: scale(1); opacity: 0.3; }
  100% { transform: scale(1.5); opacity: 0; }
}

.progress-icon {
  position: relative;
  font-size: 20px;
  color: var(--brand-primary);
  animation: spin 2s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.progress-info {
  flex: 1;
}

.progress-title {
  display: block;
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: 8px;
}

/* ============= Stats Grid ============= */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(12px);
  border-radius: var(--radius-md);
  padding: 20px 24px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 4px 16px rgba(0,0,0,0.06);
  border: 1px solid rgba(59, 130, 246, 0.08);
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.stat-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 3px;
  height: 100%;
  background: linear-gradient(180deg, var(--card-color) 0%, transparent 100%);
}

.stat-card:hover {
  box-shadow: 0 8px 24px rgba(0,0,0,0.08);
  transform: translateY(-2px);
}

/* 暗色模式 */
.dark .stat-card {
  background: rgba(30, 30, 40, 0.6);
  backdrop-filter: blur(12px);
  border-radius: var(--radius-md);
  padding: 20px 24px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 4px 16px rgba(0,0,0,0.15);
  border: 1px solid rgba(168, 85, 247, 0.15);
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.dark .stat-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 3px;
  height: 100%;
  background: linear-gradient(180deg, var(--card-color) 0%, transparent 100%);
}

.dark .stat-card:hover {
  box-shadow: 0 8px 32px rgba(0,0,0,0.2), 0 0 40px rgba(168, 85, 247, 0.15);
  border-color: rgba(168, 85, 247, 0.3);
  transform: translateY(-2px);
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  background: color-mix(in srgb, var(--card-color) 10%, transparent);
  color: var(--card-color);
  font-size: 22px;
  flex-shrink: 0;
}

.stat-body {
  display: flex;
  flex-direction: column;
}

.stat-value {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1;
  letter-spacing: -0.02em;
}

.stat-value small {
  font-size: 13px;
  font-weight: 400;
  color: var(--text-tertiary);
  margin-left: 2px;
}

.stat-label {
  font-size: 12px;
  color: var(--text-secondary);
  margin-top: 4px;
}

/* ============= Content Layout ============= */
.content-layout {
  display: grid;
  grid-template-columns: 1fr 340px;
  gap: 24px;
  margin-bottom: 24px;
}

.content-primary {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.content-secondary {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* ============= Panel ============= */

/* 暗色模式 */
.dark .panel {
  background: rgba(30, 30, 40, 0.7);
  backdrop-filter: blur(12px);
  border-radius: var(--radius-lg);
  padding: 28px;
  box-shadow: 0 8px 32px rgba(0,0,0,0.2), 0 0 40px rgba(168, 85, 247, 0.1);
  border: 1px solid rgba(168, 85, 247, 0.2);
  position: relative;
  overflow: hidden;
}

.dark .panel::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 1px;
  background: linear-gradient(90deg, transparent 0%, rgba(168, 85, 247, 0.5) 50%, transparent 100%);
}

.panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 24px;
}

.panel-title {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
}

.panel-title .el-icon {
  color: var(--brand-primary);
  font-size: 18px;
}

.panel-badge {
  background: rgba(168, 85, 247, 0.15);
  color: var(--text-secondary);
  font-size: 12px;
  font-weight: 600;
  padding: 4px 10px;
  border-radius: 100px;
}

/* ============= Elegant Tabs ============= */
.elegant-tabs {
  margin-top: -8px;
}

.elegant-tabs :deep(.el-tabs__header) {
  margin-bottom: 20px;
  padding-bottom: 12px;
  border-bottom: 1px solid rgba(168, 85, 247, 0.15);
}

.elegant-tabs :deep(.el-tabs__nav-wrap::after) {
  display: none;
}

.elegant-tabs :deep(.el-tabs__item) {
  font-size: 14px;
  font-weight: 500;
  color: #94a3b8;
  padding: 10px 24px;
  height: auto;
  border-radius: 10px;
  margin-right: 8px;
  transition: all 0.3s ease;
  background: transparent;
}

.elegant-tabs :deep(.el-tabs__item:hover) {
  background: rgba(168, 85, 247, 0.1);
  color: #e2e8f0;
}

.elegant-tabs :deep(.el-tabs__item.is-active) {
  color: #fff;
  background: rgba(168, 85, 247, 0.15);
  box-shadow: 0 0 20px rgba(168, 85, 247, 0.2);
}

.elegant-tabs :deep(.el-tabs__active-bar) {
  display: none;
}

.tab-item {
  display: flex;
  align-items: center;
  gap: 6px;
}

.markdown-content {
  max-height: 420px;
  overflow-y: auto;
  line-height: 1.8;
  font-size: 14px;
  color: var(--text-primary);
}

/* ============= Score ============= */
.score-layout {
  display: flex;
  gap: 40px;
  align-items: center;
  margin-bottom: 28px;
}

.score-gauge {
  position: relative;
  width: 140px;
  height: 140px;
  flex-shrink: 0;
}

.gauge-svg {
  width: 100%;
  height: 100%;
}

.gauge-fill {
  transition: stroke-dashoffset 1s cubic-bezier(0.4, 0, 0.2, 1);
}

.gauge-value {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
}

.gauge-number {
  font-size: 36px;
  font-weight: 700;
  color: var(--text-primary);
  display: block;
  line-height: 1;
  letter-spacing: -0.02em;
}

.gauge-unit {
  font-size: 13px;
  color: var(--text-tertiary);
}

.score-metrics {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.metric-top {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
  font-size: 13px;
  color: var(--text-secondary);
}

.metric-pct {
  font-weight: 600;
  color: var(--text-primary);
}

.metric-bar {
  height: 6px;
  background: rgba(168, 85, 247, 0.2);
  border-radius: 100px;
  overflow: hidden;
}

.metric-fill {
  height: 100%;
  border-radius: 100px;
  transition: width 1s cubic-bezier(0.4, 0, 0.2, 1);
}

.suggestions {
  background: rgba(168, 85, 247, 0.1);
  border-radius: var(--radius-sm);
  padding: 20px;
}

.suggestions-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
  font-size: 14px;
  color: var(--text-primary);
  margin-bottom: 12px;
}

.suggestions ul {
  margin: 0;
  padding-left: 18px;
}

.suggestions li {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 6px;
  line-height: 1.6;
}

/* ============= Task List ============= */
.task-list {
  max-height: 320px;
  overflow-y: auto;
}

.task-item {
  display: flex;
  gap: 12px;
  padding: 14px;
  border-radius: var(--radius-sm);
  margin-bottom: 4px;
  transition: background 0.15s;
}

.task-item:hover {
  background: rgba(168, 85, 247, 0.1);
}

.task-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
  margin-top: 5px;
}

.dot-高 { background: #EF4444; }
.dot-中 { background: #F59E0B; }
.dot-低 { background: #94A3B8; }

.task-body {
  flex: 1;
  min-width: 0;
}

.task-text {
  font-size: 13px;
  color: var(--text-primary);
  line-height: 1.4;
  display: block;
  margin-bottom: 8px;
}

.task-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.task-person {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 11px;
  color: var(--text-tertiary);
}

.task-badge {
  font-size: 10px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 100px;
  letter-spacing: 0.02em;
}

.badge-高 { background: #FEF2F2; color: #DC2626; }
.badge-中 { background: #FFFBEB; color: #D97706; }
.badge-低 { background: #F1F5F9; color: #64748B; }

/* ============= Decision List ============= */
.decision-list {
  max-height: 320px;
  overflow-y: auto;
}

.decision-item {
  display: flex;
  gap: 10px;
  padding: 10px 0;
  font-size: 13px;
  color: var(--text-primary);
  line-height: 1.5;
}

.decision-item + .decision-item {
  border-top: 1px solid var(--border-subtle);
}

.decision-bullet {
  color: var(--text-tertiary);
  flex-shrink: 0;
}

/* ============= Action List ============= */
.action-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

/* 暗色模式 */
.dark .action-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 11px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--border-default);
  background: rgba(30, 30, 40, 0.6);
  color: var(--text-primary);
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
  font-family: inherit;
}

.dark .action-btn:hover {
  border-color: var(--brand-primary);
  color: var(--brand-primary);
}

.action-btn.primary {
  background: var(--brand-primary);
  color: #fff;
  border-color: var(--brand-primary);
}

.action-btn.primary:hover {
  background: #2563EB;
}

/* ============= Tools Grid ============= */
.tools-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

/* ============= Transcript ============= */
.transcript-content {
  max-height: 360px;
  overflow-y: auto;
  font-size: 13px;
  line-height: 1.8;
  color: var(--text-primary);
  white-space: pre-wrap;
  background: rgba(168, 85, 247, 0.08);
  border-radius: var(--radius-sm);
  padding: 20px;
}

.copy-btn {
  color: var(--text-tertiary);
}

/* ============= Empty State ============= */
.empty-state {
  text-align: center;
  padding: 32px 20px;
  color: var(--text-tertiary);
  font-size: 13px;
}

/* ============= Animations ============= */
.results-section {
  animation: fadeUp 0.5s cubic-bezier(0.4, 0, 0.2, 1);
}

@keyframes fadeUp {
  from {
    opacity: 0;
    transform: translateY(16px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* ============= Responsive ============= */
@media (max-width: 1100px) {
  .content-layout {
    grid-template-columns: 1fr;
  }

  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .tools-grid {
    grid-template-columns: 1fr;
  }

  .score-layout {
    flex-direction: column;
    align-items: flex-start;
  }
}

@media (max-width: 768px) {
  .hero-content {
    grid-template-columns: 1fr;
  }

  .hero-visual {
    display: none;
  }

  .stats-grid {
    grid-template-columns: 1fr 1fr;
  }

  .main-content {
    padding: 0 16px;
  }

  .upload-section,
  .panel {
    padding: 24px;
  }
}
</style>
