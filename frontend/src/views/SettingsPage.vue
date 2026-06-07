<template>
  <div class="settings-page fade-in-up">
    <div class="page-title">
      <el-icon :size="28"><Setting /></el-icon>
      <span>系统设置</span>
    </div>

    <el-tabs v-model="settingsTab" type="border-card" class="glass-tabs">
      <!-- DeepSeek API 配置 -->
      <el-tab-pane label="DeepSeek API" name="deepseek">
        <div class="glass-card">
          <h3 style="margin-bottom: 8px; color: var(--accent);">
            <el-icon><Connection /></el-icon> DeepSeek API 配置
          </h3>
          <p style="color: var(--text-secondary); font-size: 13px; margin-bottom: 24px;">
            配置自己的 DeepSeek API Key，即可使用 AI 纠错 / 总结 / 表格 / JSON / 问答功能。
            <a href="https://platform.deepseek.com/api_keys" target="_blank" style="color: var(--accent);">
              获取 API Key →
            </a>
          </p>

          <el-form :model="deepseekForm" label-width="140px" size="large">
            <el-form-item label="API 地址">
              <el-input v-model="deepseekForm.api_url" placeholder="https://api.deepseek.com/v1">
                <template #prepend>URL</template>
              </el-input>
            </el-form-item>

            <el-form-item label="API Key">
              <el-input
                v-model="deepseekForm.api_key"
                type="password"
                show-password
                placeholder="sk-xxxxxxxxxxxxxxxx"
              >
                <template #prepend>Key</template>
              </el-input>
              <div style="color: var(--text-secondary); font-size: 12px; margin-top: 4px;">
                密钥仅保存在本机数据库中，不会上传到任何第三方服务器
              </div>
            </el-form-item>

            <el-form-item label="模型名称">
              <el-select v-model="deepseekForm.model" style="width: 100%;">
                <el-option label="deepseek-chat" value="deepseek-chat" />
                <el-option label="deepseek-chat-v4" value="deepseek-chat-v4" />
                <el-option label="deepseek-reasoner" value="deepseek-reasoner" />
              </el-select>
            </el-form-item>

            <el-form-item label="Max Tokens">
              <el-input-number v-model="deepseekForm.max_tokens" :min="256" :max="8192" :step="256" />
            </el-form-item>

            <el-form-item label="Temperature">
              <el-slider v-model="deepseekForm.temperature" :min="0" :max="2" :step="0.1" show-input />
            </el-form-item>

            <el-form-item>
              <el-button type="primary" size="large" @click="saveDeepSeekConfig" :loading="saving">
                <el-icon><Check /></el-icon> 保存并生效
              </el-button>
              <el-button size="large" @click="testConnection" :loading="testing">
                <el-icon><Connection /></el-icon> 测试连接
              </el-button>
              <el-tag v-if="connectionStatus === 'success'" type="success" size="large" style="margin-left: 12px;">
                ✓ 连接成功
              </el-tag>
              <el-tag v-if="connectionStatus === 'fail'" type="danger" size="large" style="margin-left: 12px;">
                ✗ 连接失败 — 请检查 API Key
              </el-tag>
            </el-form-item>
          </el-form>
        </div>
      </el-tab-pane>

      <!-- OCR 参数配置 -->
      <el-tab-pane label="OCR 参数" name="ocr">
        <div class="glass-card">
          <h3 style="margin-bottom: 24px; color: var(--accent);">
            <el-icon><Setting /></el-icon> OCR 引擎参数
          </h3>
          <el-form :model="ocrConfig" label-width="160px" size="large">
            <el-form-item label="识别语言">
              <el-select v-model="ocrConfig.lang" style="width: 100%;">
                <el-option label="中文 / 英文混合" value="ch" />
                <el-option label="英文" value="en" />
                <el-option label="繁体中文" value="chinese_cht" />
              </el-select>
            </el-form-item>
            <el-form-item label="使用 GPU">
              <el-switch v-model="ocrConfig.use_gpu" disabled />
              <span style="margin-left: 8px; font-size: 12px; color: var(--text-secondary);">
                （低配置服务器建议关闭）
              </span>
            </el-form-item>
            <el-form-item label="文本方向分类">
              <el-switch v-model="ocrConfig.use_angle_cls" />
            </el-form-item>
            <el-form-item label="CPU 线程数">
              <el-input-number v-model="ocrConfig.cpu_threads" :min="1" :max="4" />
            </el-form-item>
            <el-form-item label="请求频率限制(次/分)">
              <el-input-number v-model="ocrConfig.rate_limit" :min="10" :max="200" :step="10" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" size="large" @click="saveOCRConfig" :loading="savingOcr">
                <el-icon><Check /></el-icon> 保存 OCR 配置
              </el-button>
              <span style="margin-left: 12px; font-size: 12px; color: var(--text-secondary);">
                部分参数需重启后端生效
              </span>
            </el-form-item>
          </el-form>
        </div>
      </el-tab-pane>

    </el-tabs>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { aiAPI, settingsAPI } from '@/api'
import { ElMessage } from 'element-plus'

const settingsTab = ref('deepseek')
const saving = ref(false)
const savingOcr = ref(false)
const testing = ref(false)
const connectionStatus = ref(null)

// ====== DeepSeek 配置 (从服务端加载) ======
const deepseekForm = reactive({
  api_url: 'https://api.deepseek.com/v1',
  api_key: '',
  model: 'deepseek-chat',
  max_tokens: 4096,
  temperature: 0.7,
})

// ====== OCR 配置 ======
const ocrConfig = reactive({
  lang: 'ch',
  use_gpu: false,
  use_angle_cls: true,
  cpu_threads: 2,
  max_upload_size: 20,
  rate_limit: 60,
})

function formatTime(t) {
  if (!t) return '-'
  return new Date(t).toLocaleString('zh-CN')
}

// ====== DeepSeek 保存 ======
async function saveDeepSeekConfig() {
  saving.value = true
  connectionStatus.value = null
  try {
    await settingsAPI.batchUpdate({
      deepseek_api_url: deepseekForm.api_url,
      deepseek_api_key: deepseekForm.api_key,
      deepseek_model: deepseekForm.model,
      deepseek_max_tokens: String(deepseekForm.max_tokens),
      deepseek_temperature: String(deepseekForm.temperature),
    })
    ElMessage.success('DeepSeek 配置已保存并生效')
  } catch (e) {
    ElMessage.error('保存失败: ' + (e.response?.data?.detail || e.message))
  } finally {
    saving.value = false
  }
}

// ====== 测试连接 ======
async function testConnection() {
  if (!deepseekForm.api_key) {
    ElMessage.warning('请先填写 API Key')
    return
  }
  // 先保存再测试
  await saveDeepSeekConfig()
  testing.value = true
  connectionStatus.value = null
  try {
    const res = await aiAPI.testConnection()
    if (res.success) {
      connectionStatus.value = 'success'
      ElMessage.success('DeepSeek API 连接成功！')
    } else {
      connectionStatus.value = 'fail'
      ElMessage.error(res.data?.error || '连接失败 — 请检查 API Key 和地址')
    }
  } catch (e) {
    connectionStatus.value = 'fail'
    ElMessage.error('连接测试失败')
  } finally {
    testing.value = false
  }
}

// ====== OCR 保存 ======
async function saveOCRConfig() {
  savingOcr.value = true
  try {
    await settingsAPI.batchUpdate({
      ocr_lang: ocrConfig.lang,
      ocr_use_angle_cls: String(ocrConfig.use_angle_cls),
      ocr_cpu_threads: String(ocrConfig.cpu_threads),
    })
    ElMessage.success('OCR 配置已保存（部分参数需重启后端生效）')
  } catch (e) {
    ElMessage.error('保存失败')
  } finally {
    savingOcr.value = false
  }
}

// ====== 初始化 ======
onMounted(async () => {
  // 从服务端加载已保存的设置
  try {
    const res = await settingsAPI.getAll()
    if (res.settings) {
      const s = res.settings
      if (s.deepseek_api_url) deepseekForm.api_url = s.deepseek_api_url
      if (s.deepseek_api_key) deepseekForm.api_key = s.deepseek_api_key
      if (s.deepseek_model) deepseekForm.model = s.deepseek_model
      if (s.deepseek_max_tokens) deepseekForm.max_tokens = parseInt(s.deepseek_max_tokens) || 4096
      if (s.deepseek_temperature) deepseekForm.temperature = parseFloat(s.deepseek_temperature) || 0.7
      if (s.ocr_lang) ocrConfig.lang = s.ocr_lang
      if (s.ocr_use_angle_cls) ocrConfig.use_angle_cls = s.ocr_use_angle_cls === 'true'
      if (s.ocr_cpu_threads) ocrConfig.cpu_threads = parseInt(s.ocr_cpu_threads) || 2
    }
  } catch (e) {
    console.warn('加载服务端设置失败，使用默认值:', e.message)
  }
})
</script>

<style scoped>
.glass-tabs {
  background: var(--bg-card);
  border: 1px solid var(--border-glass);
  border-radius: 16px;
  overflow: hidden;
}
</style>
