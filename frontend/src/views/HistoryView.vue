<template>
  <div class="history-view">
    <div class="page-header">
      <div class="header-title-section">
        <div class="title-icon">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M4 4H20C21.1 4 22 4.9 22 6V18C22 19.1 21.1 20 20 20H4C2.9 20 2 19.1 2 18V6C2 4.9 2.9 4 4 4Z" stroke="currentColor" stroke-width="1.5" fill="none"/>
            <path d="M8 7H16" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
            <path d="M8 11H14" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
            <path d="M8 15H12" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
          </svg>
        </div>
        <div>
          <h2>历史会议记录</h2>
          <p class="header-subtitle">查看和管理所有已生成的会议纪要</p>
        </div>
      </div>
      <div class="header-actions">
        <div class="search-wrapper">
          <el-input
            v-model="searchKeyword"
            placeholder="搜索会议标题、摘要或关键词"
            prefix-icon="Search"
            clearable
            class="search-input"
            @clear="loadHistory"
            @keyup.enter="searchRecords"
          />
        </div>
        <el-button @click="loadHistory" :icon="Refresh" class="action-btn">刷新</el-button>
        <el-button type="danger" :icon="Delete" @click="confirmClearAll" plain class="action-btn danger-btn">清空全部</el-button>
      </div>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-row" v-if="historyList.length > 0">
      <div class="stat-card">
        <div class="stat-icon">
          <el-icon><Document /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ total }}</div>
          <div class="stat-label">总会议数</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">
          <el-icon><Timer /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ totalDuration }}</div>
          <div class="stat-label">总会议时长</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">
          <el-icon><Star /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ avgScore }}</div>
          <div class="stat-label">平均效率分</div>
        </div>
      </div>
    </div>

    <!-- 历史记录列表 -->
    <div class="history-list" v-loading="loading">
      <div v-if="historyList.length === 0" class="empty-state">
        <el-empty description="暂无历史记录，上传会议音频后会自动保存" />
      </div>

      <div v-for="record in historyList" :key="record.id" class="history-card">
        <div class="card-header">
          <div class="header-left">
            <div class="record-icon-wrapper">
              <span class="record-icon">📄</span>
            </div>
            <div class="record-info">
              <div class="record-title">{{ record.title }}</div>
              <div class="record-meta">
                <span class="meta-item"><el-icon><Calendar /></el-icon> {{ record.date }}</span>
                <span class="meta-item"><el-icon><Timer /></el-icon> {{ formatDuration(record.duration) }}</span>
                <span class="meta-item"><el-icon><User /></el-icon> {{ record.attendees?.join(', ') || '未识别' }}</span>
              </div>
            </div>
          </div>
          <div class="header-right">
            <div class="score-tag" :class="getScoreClass(record.efficiency_score?.overall)">
              <span class="score-value">{{ record.efficiency_score?.overall || 0 }}</span>
              <span class="score-label">分</span>
            </div>
            <el-button text class="detail-btn" @click="viewDetail(record)">
              <el-icon><View /></el-icon> 查看详情
            </el-button>
            <el-button text class="delete-btn" type="danger" @click="confirmDelete(record)">
              <el-icon><Delete /></el-icon> 删除
            </el-button>
          </div>
        </div>
        <div class="card-body">
          <div class="summary-preview">{{ record.summary || '暂无摘要' }}</div>
          <div class="tags">
            <el-tag v-for="kw in record.keywords?.slice(0, 5)" :key="kw" size="small" effect="plain" class="keyword-tag">
              {{ kw }}
            </el-tag>
          </div>
        </div>
      </div>
    </div>

    <!-- 分页 -->
    <div class="pagination" v-if="historyList.length > 0">
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :total="total"
        :page-sizes="[10, 20, 50]"
        layout="total, sizes, prev, pager, next"
        @current-change="loadHistory"
        @size-change="loadHistory"
      />
    </div>

    <!-- 详情弹窗 -->
    <el-dialog v-model="showDetail" :title="detailRecord?.title || '会议详情'" width="860px" class="detail-dialog" destroy-on-close>
      <div v-if="detailRecord" class="detail-content">
        <div class="detail-header-info">
          <div class="detail-meta-grid">
            <div class="detail-meta-item">
              <div class="meta-label">会议时间</div>
              <div class="meta-value"><el-icon><Calendar /></el-icon> {{ detailRecord.date }}</div>
            </div>
            <div class="detail-meta-item">
              <div class="meta-label">参会人员</div>
              <div class="meta-value"><el-icon><User /></el-icon> {{ detailRecord.attendees?.join(', ') || '未识别' }}</div>
            </div>
            <div class="detail-meta-item">
              <div class="meta-label">会议时长</div>
              <div class="meta-value"><el-icon><Timer /></el-icon> {{ formatDuration(detailRecord.duration) }}</div>
            </div>
            <div class="detail-meta-item">
              <div class="meta-label">效率评分</div>
              <div class="meta-value">
                <div class="score-tag large" :class="getScoreClass(detailRecord.efficiency_score?.overall)">
                  <span class="score-value">{{ detailRecord.efficiency_score?.overall || 0 }}</span>
                  <span class="score-label">分</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <el-divider />

        <div class="detail-section">
          <div class="section-header">
            <span class="section-icon">📝</span>
            <h4>会议摘要</h4>
          </div>
          <div class="section-content summary-content">{{ detailRecord.summary || '暂无' }}</div>
        </div>

        <div class="detail-section" v-if="detailRecord.multi_dimension_summary?.executive">
          <div class="section-header">
            <span class="section-icon">👔</span>
            <h4>老板视角</h4>
          </div>
          <div class="section-content">{{ detailRecord.multi_dimension_summary.executive }}</div>
        </div>

        <div class="detail-section" v-if="detailRecord.action_items?.length">
          <div class="section-header">
            <span class="section-icon">✅</span>
            <h4>待办任务</h4>
          </div>
          <div class="task-list">
            <div v-for="(item, idx) in detailRecord.action_items" :key="idx" class="task-item">
              <div class="task-name">{{ item.task }}</div>
              <div class="task-meta">
                <span class="task-assignee">@{{ item.assignee || '待定' }}</span>
                <el-tag :type="item.priority === '高' ? 'danger' : 'warning'" size="small" effect="light">{{ item.priority }}</el-tag>
              </div>
            </div>
          </div>
        </div>

        <div class="detail-section" v-if="detailRecord.decisions?.length">
          <div class="section-header">
            <span class="section-icon">📌</span>
            <h4>会议决策</h4>
          </div>
          <ul class="decision-list">
            <li v-for="(d, idx) in detailRecord.decisions" :key="idx">{{ d.content || d }}</li>
          </ul>
        </div>

        <div class="detail-section">
          <div class="section-header">
            <span class="section-icon">📄</span>
            <h4>完整会议记录</h4>
          </div>
          <div class="transcript-content">{{ detailRecord.transcript }}</div>
        </div>
      </div>

      <template #footer>
        <el-button @click="showDetail = false" class="cancel-btn">关闭</el-button>
        <el-button type="primary" @click="copyTranscript" class="copy-btn">
          <el-icon><CopyDocument /></el-icon> 复制全文
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Calendar, Timer, User, View, Delete, Refresh, Search, CopyDocument, Document, Star
} from '@element-plus/icons-vue'
import {
  getHistoryList, deleteHistoryRecord, clearAllHistory, searchHistory, getHistoryDetail
} from '@/api/meeting'

const historyList = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const searchKeyword = ref('')
const showDetail = ref(false)
const detailRecord = ref(null)

// 计算总时长
const totalDuration = computed(() => {
  const totalSeconds = historyList.value.reduce((sum, record) => sum + (record.duration || 0), 0)
  const hours = Math.floor(totalSeconds / 3600)
  const minutes = Math.floor((totalSeconds % 3600) / 60)
  if (hours > 0) return `${hours}小时${minutes}分钟`
  return `${minutes}分钟`
})

// 计算平均分
const avgScore = computed(() => {
  if (historyList.value.length === 0) return '--'
  const sum = historyList.value.reduce((acc, record) => acc + (record.efficiency_score?.overall || 0), 0)
  return Math.round(sum / historyList.value.length)
})

// 加载历史记录
const loadHistory = async () => {
  loading.value = true
  try {
    const res = await getHistoryList(pageSize.value, (currentPage.value - 1) * pageSize.value)
    if (res.success) {
      historyList.value = res.data
      total.value = res.total
    }
  } catch (error) {
    console.error(error)
    ElMessage.error('加载历史记录失败')
  } finally {
    loading.value = false
  }
}

// 搜索
const searchRecords = async () => {
  if (!searchKeyword.value.trim()) {
    loadHistory()
    return
  }
  loading.value = true
  try {
    const res = await searchHistory(searchKeyword.value)
    if (res.success) {
      historyList.value = res.data
      total.value = res.total
    }
  } catch (error) {
    ElMessage.error('搜索失败')
  } finally {
    loading.value = false
  }
}

// 查看详情
const viewDetail = async (record) => {
  try {
    const res = await getHistoryDetail(record.id)
    if (res.success) {
      detailRecord.value = res.data
      showDetail.value = true
    }
  } catch (error) {
    ElMessage.error('获取详情失败')
  }
}

// 删除记录
const confirmDelete = (record) => {
  ElMessageBox.confirm(`确定要删除「${record.title}」吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning',
    customClass: 'custom-message-box'
  }).then(async () => {
    try {
      const res = await deleteHistoryRecord(record.id)
      if (res.success) {
        ElMessage.success('删除成功')
        loadHistory()
      }
    } catch (error) {
      ElMessage.error('删除失败')
    }
  })
}

// 清空全部
const confirmClearAll = () => {
  ElMessageBox.confirm('确定要清空所有历史记录吗？此操作不可恢复。', '警告', {
    confirmButtonText: '确定清空',
    cancelButtonText: '取消',
    type: 'error',
    customClass: 'custom-message-box'
  }).then(async () => {
    try {
      const res = await clearAllHistory()
      if (res.success) {
        ElMessage.success('已清空所有历史记录')
        loadHistory()
      }
    } catch (error) {
      ElMessage.error('清空失败')
    }
  })
}

// 复制全文
const copyTranscript = () => {
  if (detailRecord.value?.transcript) {
    navigator.clipboard.writeText(detailRecord.value.transcript)
    ElMessage.success('已复制到剪贴板')
  }
}

// 格式化时长
const formatDuration = (seconds) => {
  if (!seconds) return '0分钟'
  const mins = Math.floor(seconds / 60)
  const secs = Math.floor(seconds % 60)
  if (mins === 0) return `${secs}秒`
  if (secs === 0) return `${mins}分钟`
  return `${mins}分钟${secs}秒`
}

// 获取评分样式类
const getScoreClass = (score) => {
  if (score >= 80) return 'score-excellent'
  if (score >= 60) return 'score-good'
  if (score >= 40) return 'score-normal'
  return 'score-poor'
}

onMounted(() => {
  loadHistory()
})
</script>

<style scoped>
.history-view {
  padding: 28px 32px;
  background: transparent;
  min-height: 100vh;
}

/* 页面头部 */
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 28px;
  flex-wrap: wrap;
  gap: 20px;
  background: white;
  padding: 20px 28px;
  border-radius: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

.header-title-section {
  display: flex;
  align-items: center;
  gap: 16px;
}

.title-icon {
  width: 48px;
  height: 48px;
  background: linear-gradient(135deg, #1a56db 0%, #1e40af 100%);
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.page-header h2 {
  margin: 0;
  font-size: 22px;
  font-weight: 600;
  color: #1e293b;
  letter-spacing: -0.3px;
}

.header-subtitle {
  margin: 4px 0 0;
  font-size: 13px;
  color: #64748b;
}

.header-actions {
  display: flex;
  gap: 12px;
  align-items: center;
}

.search-wrapper {
  position: relative;
}

.search-input {
  width: 300px;
}

.search-input :deep(.el-input__wrapper) {
  border-radius: 40px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04);
  border: 1px solid #e2e8f0;
}

.action-btn {
  border-radius: 40px;
  padding: 8px 20px;
  font-weight: 500;
}

.danger-btn {
  border-color: #fee2e2;
  color: #dc2626;
}

.danger-btn:hover {
  background: #fef2f2;
  border-color: #fecaca;
}

/* 统计卡片 */
.stats-row {
  display: flex;
  gap: 20px;
  margin-bottom: 28px;
}

.stat-card {
  background: white;
  border-radius: 20px;
  padding: 16px 24px;
  display: flex;
  align-items: center;
  gap: 16px;
  flex: 1;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
  transition: transform 0.2s, box-shadow 0.2s;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.06);
}

.stat-icon {
  width: 48px;
  height: 48px;
  background: linear-gradient(135deg, #eef2ff 0%, #e0e7ff 100%);
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  color: #1e40af;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #0f172a;
  line-height: 1.2;
}

.stat-label {
  font-size: 13px;
  color: #64748b;
  margin-top: 4px;
}

/* 历史列表 */
.history-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.history-card {
  background: white;
  border-radius: 20px;
  padding: 20px 24px;
  transition: all 0.25s ease;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
  border: 1px solid transparent;
}

.history-card:hover {
  box-shadow: 0 12px 24px -12px rgba(0, 0, 0, 0.12);
  border-color: #bfdbfe;
  transform: translateY(-2px);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
  flex-wrap: wrap;
  gap: 12px;
}

.header-left {
  display: flex;
  gap: 16px;
  flex: 1;
}

.record-icon-wrapper {
  width: 44px;
  height: 44px;
  background: #f8fafc;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.record-icon {
  font-size: 22px;
}

.record-info {
  flex: 1;
}

.record-title {
  font-size: 17px;
  font-weight: 600;
  color: #0f172a;
  margin-bottom: 6px;
  line-height: 1.4;
}

.record-meta {
  display: flex;
  gap: 18px;
  flex-wrap: wrap;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 12px;
  color: #64748b;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.score-tag {
  display: flex;
  align-items: baseline;
  gap: 2px;
  padding: 6px 12px;
  border-radius: 30px;
  font-weight: 600;
}

.score-tag .score-value {
  font-size: 18px;
  font-weight: 700;
}

.score-tag .score-label {
  font-size: 12px;
  font-weight: 500;
}

.score-excellent {
  background: #ecfdf5;
  color: #059669;
}

.score-good {
  background: #eff6ff;
  color: #2563eb;
}

.score-normal {
  background: #fffbeb;
  color: #d97706;
}

.score-poor {
  background: #fef2f2;
  color: #dc2626;
}

.score-tag.large {
  padding: 8px 16px;
}

.score-tag.large .score-value {
  font-size: 20px;
}

.detail-btn {
  color: #475569;
  font-weight: 500;
}

.detail-btn:hover {
  color: #2563eb;
  background: #eff6ff;
}

.delete-btn {
  color: #94a3b8;
}

.delete-btn:hover {
  color: #dc2626;
  background: #fef2f2;
}

.card-body {
  padding-left: 60px;
}

.summary-preview {
  font-size: 13px;
  color: #334155;
  line-height: 1.55;
  margin-bottom: 12px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.keyword-tag {
  background: #f1f5f9;
  border: none;
  color: #475569;
  border-radius: 20px;
}

.empty-state {
  padding: 80px 20px;
  text-align: center;
  background: white;
  border-radius: 24px;
}

.pagination {
  margin-top: 28px;
  display: flex;
  justify-content: flex-end;
  background: white;
  padding: 16px 24px;
  border-radius: 16px;
}

/* 详情弹窗样式 */
.detail-dialog :deep(.el-dialog) {
  border-radius: 24px;
}

.detail-dialog :deep(.el-dialog__header) {
  padding: 20px 24px;
  border-bottom: 1px solid #eef2f6;
  margin-right: 0;
}

.detail-dialog :deep(.el-dialog__title) {
  font-weight: 600;
  font-size: 18px;
  color: #0f172a;
}

.detail-dialog :deep(.el-dialog__body) {
  padding: 24px;
}

.detail-header-info {
  background: #f8fafc;
  border-radius: 20px;
  padding: 20px;
  margin-bottom: 8px;
}

.detail-meta-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

.detail-meta-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.meta-label {
  font-size: 12px;
  color: #64748b;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.meta-value {
  font-size: 14px;
  color: #1e293b;
  display: flex;
  align-items: center;
  gap: 6px;
  font-weight: 500;
}

.detail-section {
  margin: 24px 0;
}

.section-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 14px;
}

.section-icon {
  font-size: 18px;
}

.section-header h4 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #0f172a;
}

.section-content {
  font-size: 14px;
  line-height: 1.65;
  color: #334155;
  background: #fafcff;
  padding: 16px;
  border-radius: 16px;
  border: 1px solid #eef2ff;
}

.summary-content {
  background: linear-gradient(135deg, #fafcff 0%, #ffffff 100%);
}

.task-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  background: #fafcff;
  border-radius: 16px;
  padding: 4px;
}

.task-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: white;
  border-radius: 14px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.03);
  border: 1px solid #eef2ff;
}

.task-name {
  font-weight: 500;
  color: #1e293b;
}

.task-meta {
  display: flex;
  align-items: center;
  gap: 12px;
}

.task-assignee {
  font-size: 12px;
  color: #3b82f6;
  background: #eff6ff;
  padding: 4px 10px;
  border-radius: 20px;
}

.decision-list {
  margin: 0;
  padding-left: 20px;
  color: #334155;
  line-height: 1.7;
}

.decision-list li {
  margin: 8px 0;
}

.transcript-content {
  max-height: 320px;
  overflow-y: auto;
  font-size: 13px;
  line-height: 1.65;
  color: #475569;
  white-space: pre-wrap;
  background: #fafcff;
  padding: 16px;
  border-radius: 16px;
  border: 1px solid #eef2ff;
  font-family: 'SF Mono', 'Fira Code', monospace;
}

.cancel-btn {
  border-radius: 40px;
}

.copy-btn {
  border-radius: 40px;
  background: linear-gradient(135deg, #1a56db 0%, #1e40af 100%);
  border: none;
}

.copy-btn:hover {
  background: linear-gradient(135deg, #1e40af 0%, #1e3a8a 100%);
  opacity: 0.95;
}

/* 自定义滚动条 */
.transcript-content::-webkit-scrollbar {
  width: 6px;
}

.transcript-content::-webkit-scrollbar-track {
  background: #eef2ff;
  border-radius: 4px;
}

.transcript-content::-webkit-scrollbar-thumb {
  background: #cbd5e1;
  border-radius: 4px;
}

.transcript-content::-webkit-scrollbar-thumb:hover {
  background: #94a3b8;
}

/* 响应式 */
@media (max-width: 768px) {
  .history-view {
    padding: 16px;
  }

  .page-header {
    flex-direction: column;
    align-items: stretch;
  }

  .header-actions {
    flex-wrap: wrap;
  }

  .search-input {
    width: 100%;
  }

  .stats-row {
    flex-direction: column;
  }

  .card-body {
    padding-left: 16px;
  }

  .detail-meta-grid {
    grid-template-columns: 1fr;
    gap: 12px;
  }
}


</style>

<style>
/* 全局消息框样式 */
.custom-message-box {
  border-radius: 20px !important;
}
.custom-message-box .el-message-box__btns button {
  border-radius: 40px !important;
}
</style>
