<template>
  <el-card class="chat-assistant" shadow="never">
    <div class="chat-header">
      <span>🤖 AI 智能问答</span>
      <el-badge :value="unreadCount" :hidden="unreadCount === 0">
        <el-button text @click="dialogVisible = true">
          <el-icon><ChatDotRound /></el-icon> 打开助手
        </el-button>
      </el-badge>
    </div>

    <el-dialog v-model="dialogVisible" title="AI 会议助手" width="600px" :fullscreen="isMobile">
      <div class="chat-container">
        <div class="chat-messages" ref="messagesRef">
          <div v-for="(msg, i) in messages" :key="i" :class="['message', msg.role]">
            <div class="avatar">
              <el-avatar :size="32" :icon="msg.role === 'user' ? UserFilled : Service" />
            </div>
            <div class="content">
              <div class="name">{{ msg.role === 'user' ? '我' : 'AI助手' }}</div>
              <div class="text" v-html="msg.content"></div>
            </div>
          </div>
          <div v-if="loading" class="message assistant">
            <div class="avatar">
              <el-avatar :size="32" :icon="Service" />
            </div>
            <div class="content">
              <div class="name">AI助手</div>
              <div class="typing">
                <span></span><span></span><span></span>
              </div>
            </div>
          </div>
        </div>

        <div class="chat-suggestions">
          <el-tag v-for="q in suggestions" :key="q" @click="sendMessage(q)" size="small">
            {{ q }}
          </el-tag>
        </div>

        <div class="chat-input">
          <el-input
            v-model="inputText"
            placeholder="询问会议相关内容..."
            @keyup.enter="sendMessage"
            :disabled="loading"
          >
            <template #append>
              <el-button :loading="loading" @click="sendMessage">
                <el-icon><Promotion /></el-icon> 发送
              </el-button>
            </template>
          </el-input>
        </div>
      </div>
    </el-dialog>
  </el-card>
</template>

<script setup>
import { ref, nextTick, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { ChatDotRound, UserFilled, Service, Promotion } from '@element-plus/icons-vue'
import { chatWithMeeting } from '@/api/meeting'

const props = defineProps({
  transcript: { type: String, default: '' },
  minutes: { type: Object, default: () => ({}) }
})

const dialogVisible = ref(false)
const loading = ref(false)
const inputText = ref('')
const messages = ref([])
const unreadCount = ref(0)
const messagesRef = ref(null)

const isMobile = computed(() => window.innerWidth < 768)

const suggestions = [
  '本次会议有哪些待办任务？',
  '会议做出了什么决策？',
  '谁负责什么工作？',
  '下次会议什么时候开？',
  '总结一下本次会议',
  '有哪些风险需要关注？'
]

const scrollToBottom = async () => {
  await nextTick()
  if (messagesRef.value) {
    messagesRef.value.scrollTop = messagesRef.value.scrollHeight
  }
}

const sendMessage = async (text = null) => {
  const question = text || inputText.value.trim()
  if (!question) return

  inputText.value = ''

  messages.value.push({ role: 'user', content: question })
  unreadCount.value = messages.value.filter(m => m.role === 'assistant' && !m.read).length
  await scrollToBottom()

  loading.value = true

  try {
    const context = `会议转录文本：${props.transcript}\n会议纪要：${JSON.stringify(props.minutes)}`
    
    // 构建对话历史（仅包含之前的对话）
    const history = messages.value.slice(0, -1).map(m => ({
      role: m.role,
      content: m.content
    }))
    
    const res = await chatWithMeeting({ question, context, history })

    if (res.success) {
      messages.value.push({ role: 'assistant', content: res.answer })
      unreadCount.value = messages.value.filter(m => m.role === 'assistant' && !m.read).length
    } else {
      messages.value.push({ role: 'assistant', content: '抱歉，我暂时无法回答这个问题。' })
    }
  } catch (error) {
    messages.value.push({ role: 'assistant', content: '网络错误，请稍后重试。' })
  } finally {
    loading.value = false
    await scrollToBottom()
  }
}
</script>

<style scoped>
.chat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 16px;
  font-weight: 500;
}

.chat-container {
  height: 500px;
  display: flex;
  flex-direction: column;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
}

.message {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.message.user {
  flex-direction: row-reverse;
}

.message.user .content {
  background: #409eff;
  color: #fff;
}

.message.assistant .content {
  background: #f4f4f5;
}

.content {
  max-width: 70%;
  padding: 10px 14px;
  border-radius: 12px;
}

.name {
  font-size: 12px;
  margin-bottom: 4px;
  opacity: 0.7;
}

.text {
  font-size: 14px;
  line-height: 1.5;
  word-break: break-word;
}

.typing span {
  display: inline-block;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #999;
  margin: 0 2px;
  animation: typing 1.4s infinite;
}

.typing span:nth-child(2) { animation-delay: 0.2s; }
.typing span:nth-child(3) { animation-delay: 0.4s; }

@keyframes typing {
  0%, 60%, 100% { opacity: 0.3; transform: translateY(0); }
  30% { opacity: 1; transform: translateY(-6px); }
}

.chat-suggestions {
  padding: 12px 16px;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  border-top: 1px solid #eee;
  border-bottom: 1px solid #eee;
}

.chat-suggestions .el-tag {
  cursor: pointer;
  transition: all 0.2s;
}

.chat-suggestions .el-tag:hover {
  background: #409eff;
  color: #fff;
}

.chat-input {
  padding: 12px 16px;
}
</style>
