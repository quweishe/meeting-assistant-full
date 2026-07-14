import { ref, reactive } from 'vue'
import { defineStore } from 'pinia'

export const useWorkflowStore = defineStore('workflow', () => {
  // 当前任务ID
  const currentTaskId = ref(localStorage.getItem('currentTaskId') || null)

  // 当前音频文件信息（只存元数据，不存文件对象）
  const currentAudio = ref(JSON.parse(localStorage.getItem('currentAudio') || 'null'))

  // 工作流结果
  const workflowResult = ref(JSON.parse(localStorage.getItem('workflowResult') || 'null'))

  // 处理状态
  const isProcessing = ref(localStorage.getItem('isProcessing') === 'true')

  // 跳过的任务列表
  const skippedTasks = ref(JSON.parse(localStorage.getItem('skippedTasks') || '[]'))

  // 步骤状态
  const stepsStatus = ref(JSON.parse(localStorage.getItem('stepsStatus') || '{}'))

  // 保存状态到本地存储
  const saveState = () => {
    if (currentTaskId.value) {
      localStorage.setItem('currentTaskId', currentTaskId.value)
    } else {
      localStorage.removeItem('currentTaskId')
    }

    if (currentAudio.value) {
      localStorage.setItem('currentAudio', JSON.stringify(currentAudio.value))
    } else {
      localStorage.removeItem('currentAudio')
    }

    if (workflowResult.value) {
      localStorage.setItem('workflowResult', JSON.stringify(workflowResult.value))
    } else {
      localStorage.removeItem('workflowResult')
    }

    localStorage.setItem('isProcessing', isProcessing.value)
    localStorage.setItem('skippedTasks', JSON.stringify(skippedTasks.value))
    localStorage.setItem('stepsStatus', JSON.stringify(stepsStatus.value))
  }

  // 设置当前任务
  const setCurrentTask = (taskId) => {
    currentTaskId.value = taskId
    isProcessing.value = true
    saveState()
  }

  // 设置音频信息
  const setAudio = (file) => {
    if (file) {
      currentAudio.value = {
        name: file.name,
        size: file.size,
        type: file.type,
        lastModified: file.lastModified
      }
    } else {
      currentAudio.value = null
    }
    saveState()
  }

  // 设置工作流结果
  const setResult = (result) => {
    workflowResult.value = result
    isProcessing.value = false
    saveState()
  }

  // 设置跳过任务
  const setSkippedTasks = (tasks) => {
    skippedTasks.value = tasks
    saveState()
  }

  // 更新步骤状态
  const updateStepStatus = (stepId, status, result = null, error = null, duration = null) => {
    stepsStatus.value[stepId] = {
      status,
      result,
      error,
      duration,
      updatedAt: Date.now()
    }
    saveState()
  }

  // 清除所有状态
  const clearState = () => {
    currentTaskId.value = null
    currentAudio.value = null
    workflowResult.value = null
    isProcessing.value = false
    // 不清除跳过任务和步骤状态，保留用户配置
    saveState()
  }

  // 重置工作流（清除结果，保留配置）
  const resetWorkflow = () => {
    workflowResult.value = null
    isProcessing.value = false
    currentTaskId.value = null
    // 重置步骤状态为pending
    for (const key in stepsStatus.value) {
      if (stepsStatus.value[key].status === 'success' || stepsStatus.value[key].status === 'error') {
        stepsStatus.value[key].status = 'pending'
      }
    }
    saveState()
  }

  // 恢复文件对象（从存储的元数据）
  const restoreFile = () => {
    if (currentAudio.value && currentAudio.value.name) {
      // 注意：无法完全恢复File对象，需要用户重新选择
      // 但我们可以保存文件信息提示用户
      return currentAudio.value
    }
    return null
  }

  return {
    currentTaskId,
    currentAudio,
    workflowResult,
    isProcessing,
    skippedTasks,
    stepsStatus,
    setCurrentTask,
    setAudio,
    setResult,
    setSkippedTasks,
    updateStepStatus,
    clearState,
    resetWorkflow,
    restoreFile,
    saveState
  }
})
