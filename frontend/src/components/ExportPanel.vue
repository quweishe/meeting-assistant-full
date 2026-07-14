<template>
  <el-card class="export-panel" shadow="never">
    <div class="export-header">
      <span>📤 导出与同步</span>
    </div>

    <div class="export-actions">
      <el-dropdown @command="handleExport">
        <el-button type="primary">
          <el-icon><Download /></el-icon> 导出纪要
          <el-icon class="el-icon--right"><ArrowDown /></el-icon>
        </el-button>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item command="markdown">Markdown</el-dropdown-item>
            <el-dropdown-item command="docx">Word文档</el-dropdown-item>
            <el-dropdown-item command="pdf">PDF</el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>

      <el-dropdown @command="handleSync">
        <el-button>
          <el-icon><Share /></el-icon> 同步到
          <el-icon class="el-icon--right"><ArrowDown /></el-icon>
        </el-button>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item command="feishu">飞书</el-dropdown-item>
            <el-dropdown-item command="dingtalk">钉钉</el-dropdown-item>
            <el-dropdown-item command="wework">企业微信</el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </div>
  </el-card>
</template>

<script setup>
import { ElMessage } from 'element-plus'
import { Download, Share, ArrowDown } from '@element-plus/icons-vue'
import { exportMinutes, syncToTool } from '@/api/meeting'

const props = defineProps({
  minutes: { type: Object, default: () => ({}) }
})

const handleExport = async (format) => {
  try {
    const res = await exportMinutes({ minutes: props.minutes, format })
    if (res.success) {
      if (format === 'markdown') {
        downloadFile(res.content, 'minutes.md', 'text/markdown')
      } else if (format === 'docx') {
        downloadBase64File(res.content, 'minutes.docx', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document')
      } else if (format === 'pdf') {
        downloadBase64File(res.content, 'minutes.pdf', 'application/pdf')
      }
      ElMessage.success(`导出成功：${format}`)
    } else {
      ElMessage.error('导出失败：' + (res.message || '未知错误'))
    }
  } catch (error) {
    ElMessage.error('导出失败')
  }
}

const downloadBase64File = (base64Content, filename, mimeType) => {
  const byteCharacters = atob(base64Content)
  const byteNumbers = new Array(byteCharacters.length)
  for (let i = 0; i < byteCharacters.length; i++) {
    byteNumbers[i] = byteCharacters.charCodeAt(i)
  }
  const byteArray = new Uint8Array(byteNumbers)
  const blob = new Blob([byteArray], { type: mimeType })
  const link = document.createElement('a')
  link.href = URL.createObjectURL(blob)
  link.download = filename
  link.click()
  URL.revokeObjectURL(link.href)
}

const handleSync = async (tool) => {
  try {
    await syncToTool({ tool, content: JSON.stringify(props.minutes) })
    ElMessage.success(`已同步到${tool === 'feishu' ? '飞书' : tool === 'dingtalk' ? '钉钉' : '企业微信'}`)
  } catch (error) {
    ElMessage.error('同步失败')
  }
}

const downloadFile = (content, filename, mimeType) => {
  const blob = new Blob([content], { type: mimeType })
  const link = document.createElement('a')
  link.href = URL.createObjectURL(blob)
  link.download = filename
  link.click()
  URL.revokeObjectURL(link.href)
}
</script>

<style scoped>
.export-panel {
  margin-bottom: 20px;
}

.export-header {
  font-size: 16px;
  font-weight: 500;
  margin-bottom: 16px;
}

.export-actions {
  display: flex;
  gap: 12px;
}
</style>
