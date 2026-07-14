// ========== 会议纪要相关接口 ==========

/**
 * 上传音频生成会议纪要
 */
export const uploadAudio = async (file, onUploadProgress) => {
  const formData = new FormData()
  formData.append('file', file)

  const response = await fetch('/api/meeting/upload-audio', {
    method: 'POST',
    body: formData
  })
  
  console.log('[DEBUG] HTTP 状态码:', response.status)
  console.log('[DEBUG] 响应头:', response.headers)
  
  if (!response.ok) {
    console.error('[DEBUG] HTTP 请求失败:', response.statusText)
    return { success: false, message: `HTTP错误: ${response.status}` }
  }
  
  try {
    const data = await response.json()
    console.log('[DEBUG] 解析后的JSON:', data)
    return data
  } catch (e) {
    console.error('[DEBUG] JSON解析失败:', e)
    return { success: false, message: '响应解析失败' }
  }
}

/**
 * 上传文本生成会议纪要
 */
export const uploadText = async (text) => {
  return fetch('/api/meeting/upload-text', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text })
  }).then(res => res.json())
}

// ========== Agent 工作流接口 ==========

/**
 * 执行 Agent 工作流
 */
export const agentWorkflow = async (file, options) => {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('skipped_tasks', JSON.stringify(options.skipped_tasks || []))
  formData.append('enable_translation', options.enable_translation || false)
  formData.append('enable_export', options.enable_export || false)
  formData.append('enable_sync', options.enable_sync || false)
  formData.append('target_lang', options.target_lang || 'en')
  formData.append('export_format', options.export_format || 'markdown')
  formData.append('sync_tool', options.sync_tool || 'feishu')

  const response = await fetch('/api/meeting/agent-workflow', {
    method: 'POST',
    body: formData
  })
  return response.json()
}

/**
 * 获取可用的工作流任务列表
 */
export const getWorkflowTasks = async () => {
  const response = await fetch('/api/meeting/workflow/tasks')
  return response.json()
}

// ========== 任务状态相关接口 ==========

/**
 * 获取任务状态（用于轮询）
 */
export const getTaskStatus = async (taskId) => {
  const response = await fetch(`/api/meeting/task/${taskId}/status`)
  return response.json()
}

/**
 * 获取任务结果
 */
export const getTaskResult = async (taskId) => {
  const response = await fetch(`/api/meeting/task/${taskId}/result`)
  return response.json()
}

/**
 * 获取所有任务列表
 */
export const getAllTasks = async (params = {}) => {
  const query = new URLSearchParams(params).toString()
  const response = await fetch(`/api/meeting/tasks?${query}`)
  return response.json()
}

/**
 * 取消任务
 */
export const cancelTask = async (taskId) => {
  const response = await fetch(`/api/meeting/task/${taskId}`, {
    method: 'DELETE'
  })
  return response.json()
}

// ========== 声纹识别相关接口 ==========

/**
 * 注册说话人
 */
export const registerSpeaker = async (name, file, startTime = 0, endTime = null) => {
  const formData = new FormData()
  formData.append('name', name)
  formData.append('file', file)
  formData.append('start_time', startTime.toString())
  if (endTime) {
    formData.append('end_time', endTime.toString())
  }

  try {
    const response = await fetch('/api/meeting/register-speaker', {
      method: 'POST',
      body: formData,
      headers: {
        // 注意：不要手动设置 Content-Type，浏览器会自动设置正确的 multipart/form-data 边界
      }
    })
    
    // 检查响应状态
    if (!response.ok) {
      console.error(`声纹注册请求失败，状态码: ${response.status}`)
      return { success: false, message: `请求失败: ${response.status}` }
    }
    
    const result = await response.json()
    console.log('声纹注册响应:', result)
    return result
  } catch (error) {
    console.error('声纹注册网络错误:', error)
    return { success: false, message: '网络错误，请检查后端服务是否运行' }
  }
}

/**
 * 获取已注册的说话人列表
 */
export const getSpeakers = async () => {
  const response = await fetch('/api/meeting/speakers')
  return response.json()
}

/**
 * 删除说话人
 */
export const deleteSpeaker = async (name) => {
  const response = await fetch(`/api/meeting/speaker/${name}`, {
    method: 'DELETE'
  })
  return response.json()
}

// ========== 历史记录接口 ==========

/**
 * 保存到历史记录
 */
export const saveToHistory = async (data) => {
  const response = await fetch('/api/meeting/history/save', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data)
  })
  return response.json()
}

/**
 * 获取历史记录列表
 */
export const getHistoryList = async (limit = 50, offset = 0) => {
  const response = await fetch(`/api/meeting/history/list?limit=${limit}&offset=${offset}`)
  return response.json()
}

/**
 * 获取历史记录详情
 */
export const getHistoryDetail = async (recordId) => {
  const response = await fetch(`/api/meeting/history/detail/${recordId}`)
  return response.json()
}

/**
 * 删除历史记录
 */
export const deleteHistoryRecord = async (recordId) => {
  const response = await fetch(`/api/meeting/history/delete/${recordId}`, {
    method: 'DELETE'
  })
  return response.json()
}

/**
 * 清空所有历史记录
 */
export const clearAllHistory = async () => {
  const response = await fetch('/api/meeting/history/clear', {
    method: 'DELETE'
  })
  return response.json()
}

/**
 * 搜索历史记录
 */
export const searchHistory = async (keyword) => {
  const response = await fetch(`/api/meeting/history/search?keyword=${encodeURIComponent(keyword)}`)
  return response.json()
}

// ========== 辅助功能接口 ==========

/**
 * 导出会议纪要
 */
export const exportMinutes = async (data) => {
  const response = await fetch('/api/meeting/export-minutes', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data)
  })
  return response.json()
}

/**
 * 同步到协作工具
 */
export const syncToTool = async (data) => {
  const response = await fetch('/api/meeting/sync-tool', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data)
  })
  return response.json()
}

/**
 * 翻译文本
 */
export const translateText = async (data) => {
  const response = await fetch('/api/meeting/translate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data)
  })
  return response.json()
}

/**
 * 生成双语字幕
 */
export const generateSubtitle = async (data) => {
  const response = await fetch('/api/meeting/generate-subtitle', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data)
  })
  return response.json()
}

/**
 * 安全审计
 */
export const auditContent = async (data) => {
  const response = await fetch('/api/meeting/audit', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data)
  })
  return response.json()
}

/**
 * AI智能问答
 */
export const chatWithMeeting = async (data) => {
  const response = await fetch('/api/meeting/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data)
  })
  return response.json()
}
// 获取任务状态
