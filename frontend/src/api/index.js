import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 120000,
  headers: { 'Content-Type': 'application/json' },
})

// 简洁响应提取
api.interceptors.response.use(
  (response) => response.data,
  (error) => Promise.reject(error)
)

export default api

// ====== OCR API ======
export const ocrAPI = {
  recognizeImage: (file, onProgress) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/ocr/image', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 300000,
      onUploadProgress: onProgress,
    })
  },
  recognizePDF: (file, onProgress) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/ocr/pdf', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 600000,
      onUploadProgress: onProgress,
    })
  },
  recognizeTable: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/ocr/table', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 300000,
    })
  },
}

// ====== AI API ======
export const aiAPI = {
  correct: (text) => api.post('/ai/correct', { text }),
  summary: (text, maxLength = 200) => api.post('/ai/summary', { text, max_length: maxLength }),
  extractTable: (text) => api.post('/ai/table', { text }),
  toJSON: (text, schemaHint = '') => api.post('/ai/json', { text, schema_hint: schemaHint }),
  chat: (text, question, history = null) => api.post('/ai/chat', { text, question, history }),
  testConnection: () => api.post('/ai/test-connection'),
}

// ====== 历史记录 API ======
export const historyAPI = {
  getList: (params) => api.get('/history', { params }),
  getDetail: (id) => api.get(`/history/${id}`),
  delete: (id) => api.delete(`/history/${id}`),
  batchDelete: (ids) => api.post('/history/batch-delete', ids),
  exportCSV: () => api.get('/history/export/csv', { responseType: 'blob' }),
}

// ====== 系统设置 API ======
export const settingsAPI = {
  getDeepSeekConfig: () => api.get('/settings/deepseek'),
  getAll: () => api.get('/settings/all'),
  update: (key, value) => api.put('/settings/update', { key, value }),
  batchUpdate: (settings) => api.put('/settings/batch', { settings }),
}

// ====== 统计 API ======
export const statsAPI = {
  get: () => api.get('/stats'),
}
