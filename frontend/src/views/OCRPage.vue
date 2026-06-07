<template>
  <div class="ocr-page fade-in-up">
    <div class="page-title">
      <el-icon :size="28"><Document /></el-icon>
      <span>OCR 识别</span>
    </div>

    <el-tabs v-model="activeTab" type="border-card" class="glass-tabs">
      <el-tab-pane label="图片识别" name="image">
        <div class="ocr-layout">
          <!-- 左侧上传区 -->
          <div class="upload-panel">
            <div
              class="upload-zone"
              :class="{ dragover: isDragOver }"
              @dragover.prevent="isDragOver = true"
              @dragleave.prevent="isDragOver = false"
              @drop.prevent="handleDrop('image')"
              @click="triggerUpload('image')"
            >
              <input
                ref="imageInput"
                type="file"
                accept=".jpg,.jpeg,.png,.webp"
                style="display: none"
                @change="handleFileSelect('image', $event)"
              />
              <el-icon class="upload-icon" :size="64"><UploadFilled /></el-icon>
              <div class="upload-text">点击或拖拽图片到此处</div>
              <div class="upload-hint">支持 JPG / PNG / WebP，最大 20MB</div>
            </div>
            <div v-if="imageFile" style="margin-top: 16px; text-align: center;">
              <el-tag type="primary">
                <el-icon><Picture /></el-icon>
                {{ imageFile.name }}
              </el-tag>
              <el-button type="primary" :loading="ocrLoading" @click="doOCR('image')" style="margin-left: 12px;">
                开始识别
              </el-button>
            </div>
          </div>

          <!-- 右侧结果区 -->
          <div class="result-panel" v-if="ocrResult">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
              <span style="color: var(--accent); font-weight: 600;">
                识别结果（耗时: {{ ocrResult.processing_time }}s）
              </span>
              <div>
                <el-button size="small" @click="copyResult">
                  <el-icon><CopyDocument /></el-icon> 复制
                </el-button>
              </div>
            </div>
            <div v-if="ocrResult.error" style="color: var(--danger);">{{ ocrResult.error }}</div>
            <div v-else class="result-text">{{ ocrResult.text }}</div>
          </div>
        </div>
      </el-tab-pane>

      <el-tab-pane label="PDF 识别" name="pdf">
        <div class="ocr-layout">
          <div class="upload-panel">
            <div
              class="upload-zone"
              :class="{ dragover: isDragOverPdf }"
              @dragover.prevent="isDragOverPdf = true"
              @dragleave.prevent="isDragOverPdf = false"
              @drop.prevent="handleDrop('pdf')"
              @click="triggerUpload('pdf')"
            >
              <input
                ref="pdfInput"
                type="file"
                accept=".pdf"
                style="display: none"
                @change="handleFileSelect('pdf', $event)"
              />
              <el-icon class="upload-icon" :size="64"><DocumentCopy /></el-icon>
              <div class="upload-text">点击或拖拽 PDF 到此处</div>
              <div class="upload-hint">支持多页 PDF，最大 20MB</div>
            </div>
            <div v-if="pdfFile" style="margin-top: 16px; text-align: center;">
              <el-tag type="danger">
                <el-icon><Document /></el-icon>
                {{ pdfFile.name }}
              </el-tag>
              <el-button type="primary" :loading="ocrLoading" @click="doOCR('pdf')" style="margin-left: 12px;">
                开始识别
              </el-button>
            </div>
          </div>

          <div class="result-panel" v-if="pdfResult">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
              <span style="color: var(--accent); font-weight: 600;">
                PDF 识别结果 - {{ pdfResult.page_count }} 页（耗时: {{ pdfResult.processing_time }}s）
              </span>
              <div>
                <el-button size="small" @click="copyResult">
                  <el-icon><CopyDocument /></el-icon> 复制
                </el-button>
              </div>
            </div>
            <div v-if="pdfResult.error" style="color: var(--danger);">{{ pdfResult.error }}</div>
            <div v-else>
              <div v-for="page in pdfResult.pages" :key="page.page" style="margin-bottom: 20px;">
                <div style="color: var(--accent); margin-bottom: 8px; font-weight: 600; border-bottom: 1px solid var(--border-glass); padding-bottom: 4px;">
                  第 {{ page.page }} 页
                </div>
                <div class="result-text">{{ page.text }}</div>
              </div>
            </div>
          </div>
        </div>
      </el-tab-pane>

      <el-tab-pane label="表格识别" name="table">
        <div class="ocr-layout">
          <div class="upload-panel">
            <div
              class="upload-zone"
              :class="{ dragover: isDragOverTable }"
              @dragover.prevent="isDragOverTable = true"
              @dragleave.prevent="isDragOverTable = false"
              @drop.prevent="handleDrop('table')"
              @click="triggerUpload('table')"
            >
              <input
                ref="tableInput"
                type="file"
                accept=".jpg,.jpeg,.png,.webp"
                style="display: none"
                @change="handleFileSelect('table', $event)"
              />
              <el-icon class="upload-icon" :size="64"><Grid /></el-icon>
              <div class="upload-text">点击或拖拽表格图片到此处</div>
              <div class="upload-hint">支持 JPG / PNG / WebP，自动识别表格结构</div>
            </div>
            <div v-if="tableFile" style="margin-top: 16px; text-align: center;">
              <el-tag type="warning">
                <el-icon><Picture /></el-icon>
                {{ tableFile.name }}
              </el-tag>
              <el-button type="primary" :loading="ocrLoading" @click="doOCR('table')" style="margin-left: 12px;">
                开始表格识别
              </el-button>
            </div>
          </div>

          <div class="result-panel" v-if="tableResult">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
              <span style="color: var(--accent); font-weight: 600;">
                表格识别结果（耗时: {{ tableResult.processing_time }}s）
              </span>
              <div>
                <el-button size="small" @click="copyResult">复制</el-button>
              </div>
            </div>
            <div v-if="tableResult.table_md" v-html="renderMarkdown(tableResult.table_md)" class="markdown-table-wrapper"></div>
            <div v-else style="color: var(--text-secondary);">未检测到表格结构</div>
          </div>
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ocrAPI } from '@/api'
import { ElMessage } from 'element-plus'
import { marked } from 'marked'

const activeTab = ref('image')
const ocrLoading = ref(false)

// 图片识别
const imageInput = ref(null)
const imageFile = ref(null)
const isDragOver = ref(false)
const ocrResult = ref(null)

// PDF 识别
const pdfInput = ref(null)
const pdfFile = ref(null)
const isDragOverPdf = ref(false)
const pdfResult = ref(null)

// 表格识别
const tableInput = ref(null)
const tableFile = ref(null)
const isDragOverTable = ref(false)
const tableResult = ref(null)

function triggerUpload(type) {
  if (type === 'image') imageInput.value?.click()
  else if (type === 'pdf') pdfInput.value?.click()
  else if (type === 'table') tableInput.value?.click()
}

function handleFileSelect(type, event) {
  const file = event.target.files[0]
  if (!file) return
  const maxSize = 20 * 1024 * 1024
  if (file.size > maxSize) {
    ElMessage.error('文件大小不能超过 20MB')
    return
  }
  if (type === 'image') { imageFile.value = file; ocrResult.value = null }
  else if (type === 'pdf') { pdfFile.value = file; pdfResult.value = null }
  else if (type === 'table') { tableFile.value = file; tableResult.value = null }
}

function handleDrop(type) {
  const file = event.dataTransfer?.files?.[0]
  if (!file) return
  const maxSize = 20 * 1024 * 1024
  if (file.size > maxSize) {
    ElMessage.error('文件大小不能超过 20MB')
    return
  }
  if (type === 'image') {
    isDragOver.value = false
    const validTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp']
    if (!validTypes.includes(file.type)) {
      ElMessage.error('请上传图片文件')
      return
    }
    imageFile.value = file
    ocrResult.value = null
  } else if (type === 'pdf') {
    isDragOverPdf.value = false
    if (file.type !== 'application/pdf') {
      ElMessage.error('请上传 PDF 文件')
      return
    }
    pdfFile.value = file
    pdfResult.value = null
  } else if (type === 'table') {
    isDragOverTable.value = false
    const validTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp']
    if (!validTypes.includes(file.type)) {
      ElMessage.error('请上传图片文件')
      return
    }
    tableFile.value = file
    tableResult.value = null
  }
}

async function doOCR(type) {
  ocrLoading.value = true
  try {
    if (type === 'image') {
      const res = await ocrAPI.recognizeImage(imageFile.value)
      ocrResult.value = res.data
      if (res.data?.success) ElMessage.success('识别完成')
    } else if (type === 'pdf') {
      const res = await ocrAPI.recognizePDF(pdfFile.value)
      pdfResult.value = res.data
      if (res.data?.success) ElMessage.success('PDF 识别完成')
    } else if (type === 'table') {
      const res = await ocrAPI.recognizeTable(tableFile.value)
      tableResult.value = res.data
      if (res.data?.success) ElMessage.success('表格识别完成')
    }
  } catch (err) {
    ElMessage.error(err.response?.data?.detail || '识别失败')
  } finally {
    ocrLoading.value = false
  }
}

function copyResult() {
  let text = ''
  if (activeTab.value === 'image' && ocrResult.value) {
    text = ocrResult.value.text
  } else if (activeTab.value === 'pdf' && pdfResult.value) {
    text = pdfResult.value.text
  } else if (activeTab.value === 'table' && tableResult.value) {
    text = tableResult.value.table_md || tableResult.value.text
  }
  if (text) {
    navigator.clipboard.writeText(text).then(() => {
      ElMessage.success('已复制到剪贴板')
    })
  }
}

function renderMarkdown(md) {
  if (!md) return ''
  return marked.parse(md)
}
</script>

<style scoped>
.ocr-layout {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
  min-height: 400px;
}

@media (max-width: 768px) {
  .ocr-layout {
    grid-template-columns: 1fr;
  }
}

.upload-panel {
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.result-text {
  white-space: pre-wrap;
  line-height: 1.8;
  color: var(--text-primary);
  font-size: 14px;
}

.markdown-table-wrapper table {
  width: 100%;
  border-collapse: collapse;
}

.markdown-table-wrapper th,
.markdown-table-wrapper td {
  padding: 8px 12px;
  border: 1px solid var(--border-glass);
  text-align: left;
}

.markdown-table-wrapper th {
  background: rgba(64, 158, 255, 0.1);
}

.glass-tabs {
  background: var(--bg-card);
  border: 1px solid var(--border-glass);
  border-radius: 16px;
  overflow: hidden;
}
</style>
