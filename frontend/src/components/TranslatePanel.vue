<template>
  <el-card class="translate-panel" shadow="never">
    <div class="translate-header">
      <span>🌐 多语种互译</span>
      <el-select v-model="targetLang" size="small" style="width: 120px">
        <el-option label="英语" value="en" />
        <el-option label="日语" value="ja" />
        <el-option label="韩语" value="ko" />
        <el-option label="法语" value="fr" />
        <el-option label="德语" value="de" />
        <el-option label="西班牙语" value="es" />
      </el-select>
    </div>

    <div class="translate-content">
      <div class="original-text">
        <div class="label">原文</div>
        <div class="text">{{ transcript }}</div>
      </div>
      <div class="translated-text" v-if="translated">
        <div class="label">译文（{{ langMap[targetLang] }}）</div>
        <div class="text">{{ translated }}</div>
      </div>
    </div>

    <div class="translate-actions">
      <el-button :loading="translating" @click="handleTranslate">
        <el-icon><MagicStick /></el-icon> 翻译全文
      </el-button>
      <el-button @click="generateSubtitle">
        <el-icon><Film /></el-icon> 生成双语字幕
      </el-button>
    </div>

    <el-dialog v-model="subtitleDialog" title="双语字幕" width="700px">
      <div class="subtitle-content">
        <div v-for="(item, i) in subtitles" :key="i" class="subtitle-item">
          <div class="original">{{ item.original }}</div>
          <div class="translated-text">{{ item.translated }}</div>
        </div>
      </div>
      <template #footer>
        <el-button @click="copySubtitles">复制字幕</el-button>
        <el-button type="primary" @click="downloadSubtitles">下载SRT</el-button>
      </template>
    </el-dialog>
  </el-card>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { MagicStick, Film } from '@element-plus/icons-vue'
import { translateText, generateSubtitle as genSubtitle } from '@/api/meeting'

const props = defineProps({
  transcript: { type: String, default: '' }
})

const targetLang = ref('en')
const translating = ref(false)
const translated = ref('')
const subtitleDialog = ref(false)
const subtitles = ref([])

const langMap = { en: '英语', ja: '日语', ko: '韩语', fr: '法语', de: '德语', es: '西班牙语' }

const handleTranslate = async () => {
  if (!props.transcript) {
    ElMessage.warning('暂无会议内容')
    return
  }

  translating.value = true
  try {
    const res = await translateText({ text: props.transcript, target_lang: targetLang.value })
    if (res.success) {
      translated.value = res.translated
      ElMessage.success('翻译完成')
    } else {
      ElMessage.error('翻译失败：' + (res.message || '未知错误'))
    }
  } catch (error) {
    ElMessage.error('翻译失败')
  } finally {
    translating.value = false
  }
}

const generateSubtitle = async () => {
  try {
    const res = await genSubtitle({ transcript: props.transcript, target_lang: targetLang.value })
    if (res.success) {
      subtitles.value = res.subtitles
      subtitleDialog.value = true
    } else {
      ElMessage.error('生成失败：' + (res.message || '未知错误'))
    }
  } catch (error) {
    ElMessage.error('生成失败')
  }
}

const copySubtitles = () => {
  const text = subtitles.value.map(s => `${s.original}\n${s.translated}`).join('\n\n')
  navigator.clipboard.writeText(text)
  ElMessage.success('已复制')
}

const downloadSubtitles = () => {
  let srt = ''
  subtitles.value.forEach((item, i) => {
    srt += `${i + 1}\n00:00:00,000 --> 00:00:05,000\n${item.original}\n${item.translated}\n\n`
  })
  const blob = new Blob([srt], { type: 'text/plain' })
  const link = document.createElement('a')
  link.href = URL.createObjectURL(blob)
  link.download = 'subtitles.srt'
  link.click()
  URL.revokeObjectURL(link.href)
}
</script>
