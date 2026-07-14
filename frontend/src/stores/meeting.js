import { defineStore } from 'pinia'
import { ref } from 'vue'
import { uploadAudio, uploadText } from '@/api/meeting'

const STORAGE_KEY = 'meeting-assistant-data'

export const useMeetingStore = defineStore('meeting', () => {
  const loading = ref(false)
  const currentMinutes = ref(null)
  const history = ref([])
  const error = ref(null)

  // 从 localStorage 加载数据
  const loadFromStorage = () => {
    try {
      const stored = localStorage.getItem(STORAGE_KEY)
      if (stored) {
        const data = JSON.parse(stored)
        currentMinutes.value = data.currentMinutes || null
        history.value = data.history || []
        console.log('[DEBUG] 从 localStorage 加载数据:', data)
      }
    } catch (e) {
      console.error('[DEBUG] 加载 localStorage 失败:', e)
    }
  }

  // 保存到 localStorage
  const saveToStorage = () => {
    try {
      const data = {
        currentMinutes: currentMinutes.value,
        history: history.value
      }
      localStorage.setItem(STORAGE_KEY, JSON.stringify(data))
      console.log('[DEBUG] 保存到 localStorage')
    } catch (e) {
      console.error('[DEBUG] 保存 localStorage 失败:', e)
    }
  }

  // 初始化时加载数据
  loadFromStorage()

  const processAudio = async (file) => {
    loading.value = true
    error.value = null
    try {
      console.log('[DEBUG] 开始上传音频...')
      const response = await uploadAudio(file)
      console.log('[DEBUG] 后端返回:', response)
      console.log('[DEBUG] response.success:', response?.success)
      console.log('[DEBUG] response.data:', response?.data)
      if (response && response.success) {
        console.log('[DEBUG] 设置 currentMinutes')
        console.log('[DEBUG] response.data 类型:', typeof response.data)
        console.log('[DEBUG] response.data:', JSON.stringify(response.data, null, 2))

        // 直接赋值，确保响应式更新
        currentMinutes.value = { ...response.data }
        history.value = [{ ...response.data }, ...history.value]
        saveToStorage()
        console.log('[DEBUG] currentMinutes 更新后:', currentMinutes.value)

        return response.data
      } else {
        error.value = response?.message || '未知错误'
        console.error('[DEBUG] 失败原因:', response?.message)
        return null
      }
    } catch (err) {
      error.value = err.message
      console.error('[DEBUG] 异常:', err)
      return null
    } finally {
      loading.value = false
      console.log('[DEBUG] loading 状态:', loading.value)
    }
  }

  const processText = async (text) => {
    loading.value = true
    error.value = null
    try {
      const response = await uploadText(text)
      console.log('[DEBUG] 后端返回:', response)
      if (response.success) {
        console.log('[DEBUG] response.data:', response.data)
        currentMinutes.value = response.data
        history.value.unshift(response.data)
        saveToStorage()  // 保存到 localStorage
        return response.data
      } else {
        error.value = response.message
        console.error('[DEBUG] 失败原因:', response.message)
        return null
      }
    } catch (err) {
      error.value = err.message
      console.error('[DEBUG] 异常:', err)
      return null
    } finally {
      loading.value = false
    }
  }

  const clearCurrent = () => {
    currentMinutes.value = null
  }

  return {
    loading,
    currentMinutes,
    history,
    error,
    processAudio,
    processText,
    clearCurrent
  }
})
