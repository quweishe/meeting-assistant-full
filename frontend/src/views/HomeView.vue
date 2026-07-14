<template>
  <div class="home-container">
    <el-row :gutter="24">
      <!-- 左侧输入区域 -->
      <el-col :span="12">
        <el-card class="input-card">
          <template #header>
            <span class="card-title">📤 输入会议内容</span>
          </template>

          <el-radio-group v-model="inputMethod" class="method-selector">
            <el-radio-button value="audio">上传音频</el-radio-button>
            <el-radio-button value="text">粘贴文字</el-radio-button>
          </el-radio-group>

          <!-- 音频上传 -->
          <div v-if="inputMethod === 'audio'" class="upload-area">
            <el-upload
              class="audio-upload"
              drag
              :auto-upload="false"
              :on-change="handleFileChange"
              :limit="1"
              accept=".mp3,.wav,.m4a,.mp4"
            >
              <el-icon class="upload-icon"><UploadFilled /></el-icon>
              <div class="upload-text">点击或拖拽上传音频文件</div>
              <div class="upload-hint">支持 MP3、WAV、M4A、MP4 格式</div>
            </el-upload>

            <div v-if="audioFile" class="file-info">
              <el-tag type="success">{{ audioFile.name }}</el-tag>
              <el-audio :src="audioUrl" controls class="audio-player" />
            </div>
          </div>

          <!-- 文字转录 -->
          <div v-else class="text-area">
            <el-input
              v-model="textContent"
              type="textarea"
              :rows="12"
              placeholder="例如：&#10;张三：今天我们讨论项目进度。&#10;李四：后端开发已完成80%。"
            />
            <el-button class="example-btn" text @click="loadExample">
              📋 加载示例
            </el-button>
          </div>

          <!-- 生成按钮 -->
          <el-button
            type="primary"
            size="large"
            :loading="meetingStore.loading"
            :disabled="!canGenerate"
            @click="generateMinutes"
            class="generate-btn"
          >
            🚀 生成会议纪要
          </el-button>
        </el-card>
      </el-col>

      <!-- 右侧结果区域 -->
      <el-col :span="12">
        <el-card class="result-card">
          <template #header>
            <span class="card-title">📋 会议纪要结果</span>
            <div class="card-actions" v-if="meetingStore.currentMinutes">
              <el-dropdown @command="handleExport">
                <el-button type="primary" plain size="small">
                  导出 <el-icon class="el-icon--right"><ArrowDown /></el-icon>
                </el-button>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item command="txt">📄 TXT 文本</el-dropdown-item>
                    <el-dropdown-item command="md">📝 Markdown</el-dropdown-item>
                    <el-dropdown-item command="docx">📊 Word 文档</el-dropdown-item>
                    <el-dropdown-item command="json">📋 JSON 数据</el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </div>
          </template>

          <div v-if="meetingStore.loading" class="loading-container">
            <el-icon class="is-loading"><Loading /></el-icon>
            <span>正在处理中，请稍候...</span>
          </div>

          <div v-else-if="meetingStore.currentMinutes" class="result-content">
            <!-- 统计卡片 -->
            <el-row :gutter="16" class="stats-row">
              <el-col :span="8">
                <el-statistic title="参会人数" :value="attendeesCount" />
              </el-col>
              <el-col :span="8">
                <el-statistic title="待办任务" :value="actionItemsCount" />
              </el-col>
              <el-col :span="8">
                <el-statistic title="决议事项" :value="decisionsCount" />
              </el-col>
            </el-row>

            <!-- 标签页内容 -->
            <el-tabs v-model="activeTab" class="result-tabs">
              <el-tab-pane label="📄 摘要" name="summary">
                <div class="summary-content">
                  <h4>会议摘要</h4>
                  <p>{{ meetingStore.currentMinutes.summary || '无摘要' }}</p>

                  <h4>关键词</h4>
                  <div class="keywords">
                    <el-tag v-for="kw in keywords" :key="kw" size="small">{{ kw }}</el-tag>
                  </div>
                </div>
              </el-tab-pane>

              <el-tab-pane label="💬 讨论" name="discussion">
                <div v-for="(point, idx) in keyPoints" :key="idx" class="discussion-item">
                  <el-collapse>
                    <el-collapse-item :title="point.topic">
                      <p><strong>发言人：</strong>{{ point.speaker }}</p>
                      <p>{{ point.content }}</p>
                    </el-collapse-item>
                  </el-collapse>
                </div>
                <el-empty v-if="!keyPoints.length" description="暂无关键讨论点" />
              </el-tab-pane>

              <el-tab-pane label="✅ 决议" name="decisions">
                <el-timeline>
                  <el-timeline-item
                    v-for="(decision, idx) in decisions"
                    :key="idx"
                    :timestamp="`决议 ${idx + 1}`"
                    placement="top"
                  >
                    <el-card shadow="hover">{{ decision.content }}</el-card>
                  </el-timeline-item>
                </el-timeline>
                <el-empty v-if="!decisions.length" description="暂无决议事项" />
              </el-tab-pane>

              <el-tab-pane label="📌 待办" name="tasks">
                <el-table :data="actionItems" style="width: 100%">
                  <el-table-column prop="task" label="任务" />
                  <el-table-column prop="assignee" label="负责人" width="100" />
                  <el-table-column prop="priority" label="优先级" width="80">
                    <template #default="{ row }">
                      <el-tag :type="priorityTag(row.priority)" size="small">
                        {{ row.priority }}
                      </el-tag>
                    </template>
                  </el-table-column>
                  <el-table-column prop="status" label="状态" width="80" />
                </el-table>
                <el-empty v-if="!actionItems.length" description="暂无待办任务" />
              </el-tab-pane>
            </el-tabs>
          </div>

          <div v-else class="empty-state">
            <el-empty description="在左侧输入会议内容，点击生成按钮" />
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useMeetingStore } from '@/stores/meeting'
import { UploadFilled, ArrowDown, Loading } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const meetingStore = useMeetingStore()
const inputMethod = ref('audio')
const audioFile = ref(null)
const audioUrl = ref('')
const textContent = ref('')
const activeTab = ref('summary')

// 示例会议文本
const exampleText = `张三：今天我们讨论一下项目进度。李四，你先说说开发情况。
李四：好的。后端接口已经完成80%，预计下周三可以全部完成。
王五：前端这边还有点问题，登录功能需要后端配合调整一下。
张三：具体什么问题？
王五：token过期时间太短，用户老是被踢出。
张三：李四，这个能调整吗？
李四：可以，我改成24小时过期。
王五：还有，用户反馈搜索功能太慢，需要优化。
张三：这个确实重要，李四你评估一下需要多长时间？
李四：搜索这块需要重构，大概需要3天。
张三：好，那就定下周三完成接口，下周五前把搜索优化也做完。王五你配合测试。
王五：没问题。`

const canGenerate = computed(() => {
  if (inputMethod.value === 'audio') {
    return audioFile.value !== null
  }
  return textContent.value.trim().length > 0
})

const attendeesCount = computed(() => {
  const count = meetingStore.currentMinutes?.attendees?.length || 0
  console.log('[DEBUG] attendeesCount:', count, 'attendees:', meetingStore.currentMinutes?.attendees)
  return count
})
const actionItemsCount = computed(() => {
  const count = meetingStore.currentMinutes?.action_items?.length || 0
  console.log('[DEBUG] actionItemsCount:', count, 'action_items:', meetingStore.currentMinutes?.action_items)
  return count
})
const decisionsCount = computed(() => {
  const count = meetingStore.currentMinutes?.decisions?.length || 0
  console.log('[DEBUG] decisionsCount:', count, 'decisions:', meetingStore.currentMinutes?.decisions)
  return count
})
const keywords = computed(() => {
  const kw = meetingStore.currentMinutes?.keywords || []
  console.log('[DEBUG] keywords:', kw)
  return kw
})
const keyPoints = computed(() => {
  const kp = meetingStore.currentMinutes?.key_points || []
  console.log('[DEBUG] keyPoints:', kp)
  return kp
})
const decisions = computed(() => {
  const dec = meetingStore.currentMinutes?.decisions || []
  console.log('[DEBUG] decisions:', dec)
  return dec
})
const actionItems = computed(() => {
  const ai = meetingStore.currentMinutes?.action_items || []
  console.log('[DEBUG] actionItems:', ai)
  return ai
})

const priorityTag = (priority) => {
  if (priority === '高') return 'danger'
  if (priority === '中') return 'warning'
  return 'info'
}

const handleFileChange = (file) => {
  audioFile.value = file.raw
  audioUrl.value = URL.createObjectURL(file.raw)
}

const loadExample = () => {
  textContent.value = exampleText
}

const generateMinutes = async () => {
  let result
  if (inputMethod.value === 'audio') {
    result = await meetingStore.processAudio(audioFile.value)
  } else {
    result = await meetingStore.processText(textContent.value)
  }

  if (result) {
    ElMessage.success('会议纪要生成成功！')
    activeTab.value = 'summary'
  } else if (meetingStore.error) {
    ElMessage.error(meetingStore.error)
  }
}

const handleExport = async (format) => {
  ElMessage.info(`正在导出 ${format.toUpperCase()} 格式...`)
  // 调用导出API
}
</script>

<style lang="scss" scoped>
.home-container {
  padding: 20px;
  max-width: 1400px;
  margin: 0 auto;
}

.input-card, .result-card {
  height: calc(100vh - 120px);
  overflow-y: auto;
}

.card-title {
  font-size: 18px;
  font-weight: bold;
}

.card-actions {
  float: right;
}

.method-selector {
  margin-bottom: 20px;
}

.upload-area {
  .audio-upload {
    margin-bottom: 20px;
  }
  .file-info {
    margin-top: 15px;
    .audio-player {
      margin-top: 10px;
      width: 100%;
    }
  }
}

.text-area {
  .example-btn {
    margin-top: 10px;
  }
}

.generate-btn {
  width: 100%;
  margin-top: 20px;
}

.stats-row {
  margin-bottom: 20px;
}

.keywords {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 10px;
}

.discussion-item {
  margin-bottom: 10px;
}

.loading-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 300px;
  gap: 10px;
}

.empty-state {
  height: 400px;
  display: flex;
  justify-content: center;
  align-items: center;
}
</style>
