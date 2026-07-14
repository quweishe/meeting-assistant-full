<template>
  <div class="speakers-container">
    <!-- 头部区域 -->
    <div class="page-header">
      <div class="header-left">
        <div class="header-icon">
          <svg width="32" height="32" viewBox="0 0 32 32" fill="none">
            <rect width="32" height="32" rx="8" fill="#667eea"/>
            <path d="M16 8L22 12L16 16L10 12L16 8Z" stroke="white" stroke-width="1.2" fill="none"/>
            <path d="M16 16L22 20L16 24L10 20L16 16Z" stroke="white" stroke-width="1.2" fill="none"/>
          </svg>
        </div>
        <div>
          <h1>声纹管理</h1>
          <p>注册参会人员的声纹特征，实现会议中的自动说话人识别</p>
        </div>
      </div>
      <el-button type="primary" size="large" @click="dialogVisible = true">
        <el-icon><Plus /></el-icon>
        注册声纹
      </el-button>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-row">
      <div class="stat-card">
        <div class="stat-icon">👥</div>
        <div class="stat-info">
          <span class="stat-value">{{ speakers.length }}</span>
          <span class="stat-label">已注册说话人</span>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">🎤</div>
        <div class="stat-info">
          <span class="stat-value">{{ totalSamples }}</span>
          <span class="stat-label">总样本数</span>
        </div>
      </div>
    </div>

    <!-- 说话人列表 -->
    <div class="speakers-grid" v-if="speakers.length > 0">
      <div v-for="speaker in speakers" :key="speaker.name" class="speaker-card">
        <div class="speaker-avatar">
          <el-avatar :size="56" :icon="UserFilled" />
        </div>
        <div class="speaker-info">
          <div class="speaker-name">{{ speaker.name }}</div>
          <div class="speaker-meta">
            <span class="meta-item">
              <el-icon><Calendar /></el-icon>
              {{ speaker.createdAt }}
            </span>
          </div>
        </div>
        <div class="speaker-actions">
          <el-popconfirm
            title="确定删除该说话人吗？"
            confirm-button-text="确定"
            cancel-button-text="取消"
            @confirm="deleteSpeaker(speaker)"
          >
            <template #reference>
              <el-button text type="danger" :icon="Delete">删除</el-button>
            </template>
          </el-popconfirm>
        </div>
      </div>
    </div>

    <!-- 空状态 -->
    <div v-else class="empty-state">
      <el-empty description="暂无注册的说话人">
        <el-button type="primary" @click="dialogVisible = true">立即注册</el-button>
      </el-empty>
    </div>

    <!-- 注册弹窗 -->
    <el-dialog v-model="dialogVisible" title="注册声纹" width="480px" class="register-dialog">
      <el-form :model="speakerForm" label-width="100px">
        <el-form-item label="说话人姓名" required>
          <el-input
            v-model="speakerForm.name"
            placeholder="例如：张三、李四"
            size="large"
          />
        </el-form-item>
        <el-form-item label="音频样本" required>
          <el-upload
            ref="uploadRef"
            class="upload-area"
            drag
            :auto-upload="false"
            :on-change="handleSampleChange"
            :limit="1"
            accept=".mp3,.wav"
          >
            <div class="upload-content">
              <el-icon class="upload-icon"><UploadFilled /></el-icon>
              <div class="upload-text">点击或拖拽音频文件到此区域</div>
              <div class="upload-hint">建议使用 3-5 秒的清晰录音，支持 MP3/WAV 格式</div>
            </div>
          </el-upload>
          <div v-if="speakerForm.file" class="file-info">
            <el-icon><Document /></el-icon>
            <span>{{ speakerForm.file.name }}</span>
            <el-button text type="danger" @click="clearFile">移除</el-button>
          </div>
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="registering" @click="registerSpeaker">
          确认注册
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus, Delete, UserFilled, UploadFilled, Calendar, Document } from '@element-plus/icons-vue'
import { getSpeakers, registerSpeaker as registerSpeakerApi, deleteSpeaker as deleteSpeakerApi } from '@/api/meeting'

// 状态
const speakers = ref([])
const dialogVisible = ref(false)
const registering = ref(false)
const speakerForm = ref({ name: '', file: null })
const uploadRef = ref(null)

// 计算属性
const totalSamples = computed(() => speakers.value.length)

// 加载说话人列表
const loadSpeakers = async () => {
  try {
    const res = await getSpeakers()
    console.log('说话人列表响应:', res)

    // 兼容不同的返回格式
    let speakersList = []
    if (res && res.success) {
      if (res.speakers && Array.isArray(res.speakers)) {
        speakersList = res.speakers
      } else if (res.data && Array.isArray(res.data)) {
        speakersList = res.data
      }
    } else if (res && Array.isArray(res)) {
      speakersList = res
    } else if (res && res.data && res.data.success && res.data.speakers) {
      speakersList = res.data.speakers
    }

    speakers.value = speakersList.map(s => ({
      name: typeof s === 'string' ? s : (s.name || s),
      createdAt: new Date().toLocaleDateString()
    }))
  } catch (error) {
    console.error('加载说话人列表失败:', error)
    speakers.value = []
  }
}

// 选择音频文件
const handleSampleChange = (file) => {
  speakerForm.value.file = file.raw
}

// 清除文件
const clearFile = () => {
  speakerForm.value.file = null
  uploadRef.value?.clearFiles()
}

// 注册说话人
const registerSpeaker = async () => {
  if (!speakerForm.value.name) {
    ElMessage.warning('请输入说话人姓名')
    return
  }
  if (!speakerForm.value.file) {
    ElMessage.warning('请选择音频样本')
    return
  }

  // 验证文件类型
  const validExtensions = ['.mp3', '.wav', '.m4a']
  const fileName = speakerForm.value.file.name.toLowerCase()
  const isValidType = validExtensions.some(ext => fileName.endsWith(ext))
  
  if (!isValidType) {
    ElMessage.warning('请选择有效的音频文件（MP3/WAV/M4A）')
    return
  }

  registering.value = true
  try {
    console.log('开始注册说话人:', {
      name: speakerForm.value.name,
      fileName: speakerForm.value.file.name,
      fileSize: speakerForm.value.file.size
    })
    
    const res = await registerSpeakerApi(speakerForm.value.name, speakerForm.value.file)
    
    console.log('注册响应:', res)
    
    if (res && res.success) {
      ElMessage.success('声纹注册成功')
      dialogVisible.value = false
      speakerForm.value = { name: '', file: null }
      clearFile()
      loadSpeakers()
    } else {
      ElMessage.error(res?.message || '注册失败，请检查后端服务')
    }
  } catch (error) {
    console.error('注册异常:', error)
    ElMessage.error('网络错误，请检查后端服务是否正常运行')
  } finally {
    registering.value = false
  }
}

// 删除说话人
const deleteSpeaker = async (speaker) => {
  try {
    const res = await deleteSpeakerApi(speaker.name)
    if (res && res.success) {
      ElMessage.success('删除成功')
      loadSpeakers()
    } else {
      ElMessage.error(res?.message || '删除失败')
    }
  } catch (error) {
    console.error(error)
    ElMessage.error('删除失败')
  }
}

onMounted(() => {
  loadSpeakers()
})
</script>

<style scoped>
.speakers-container {
  padding: 32px;
  max-width: 1200px;
  margin: 0 auto;
  background: transparent;
}

/* 头部 */
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 32px;
  padding-bottom: 24px;
  border-bottom: 1px solid #e8e8e8;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.header-icon svg {
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.page-header h1 {
  font-size: 24px;
  font-weight: 600;
  margin: 0 0 4px 0;
  color: #1a1a2e;
}

.page-header p {
  font-size: 14px;
  color: #666;
  margin: 0;
}

/* 统计卡片 */
.stats-row {
  display: flex;
  gap: 20px;
  margin-bottom: 32px;
}

.stat-card {
  flex: 1;
  background: #fff;
  border-radius: 16px;
  padding: 20px 24px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
  border: 1px solid #f0f0f0;
  transition: all 0.2s;
}

.stat-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  transform: translateY(-2px);
}

.stat-icon {
  font-size: 32px;
}

.stat-info {
  display: flex;
  flex-direction: column;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #1a73e8;
}

.stat-label {
  font-size: 13px;
  color: #999;
}

/* 卡片网格 */
.speakers-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 20px;
}

.speaker-card {
  background: #fff;
  border-radius: 16px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  border: 1px solid #f0f0f0;
  transition: all 0.2s;
}

.speaker-card:hover {
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.08);
  border-color: #e0e0e0;
}

.speaker-avatar {
  flex-shrink: 0;
}

.speaker-info {
  flex: 1;
}

.speaker-name {
  font-size: 16px;
  font-weight: 600;
  color: #1a1a2e;
  margin-bottom: 6px;
}

.speaker-meta {
  font-size: 12px;
  color: #999;
  display: flex;
  align-items: center;
  gap: 8px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

.speaker-actions {
  flex-shrink: 0;
}

/* 空状态 */
.empty-state {
  background: #fff;
  border-radius: 16px;
  padding: 60px;
  text-align: center;
  border: 1px solid #f0f0f0;
}

/* 弹窗样式 */
.register-dialog :deep(.el-dialog__header) {
  border-bottom: 1px solid #f0f0f0;
  padding: 20px 24px;
}

.register-dialog :deep(.el-dialog__body) {
  padding: 24px;
}

.upload-area :deep(.el-upload-dragger) {
  width: 100%;
  padding: 32px;
  border: 1px dashed #d9d9d9;
  border-radius: 12px;
  background: #fafafa;
}

.upload-content {
  text-align: center;
}

.upload-icon {
  font-size: 40px;
  color: #999;
  margin-bottom: 12px;
}

.upload-text {
  font-size: 14px;
  color: #666;
}

.upload-hint {
  font-size: 12px;
  color: #999;
  margin-top: 8px;
}

.file-info {
  margin-top: 12px;
  padding: 10px 12px;
  background: #f5f7fa;
  border-radius: 8px;
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
}

</style>
