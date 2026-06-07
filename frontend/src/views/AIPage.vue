<template>
  <div class="ai-page fade-in-up">
    <div class="page-title">
      <el-icon :size="28"><MagicStick /></el-icon>
      <span>AI 增强</span>
      <el-tag type="warning" size="small" style="margin-left: 12px;">DeepSeek AI</el-tag>
    </div>

    <!-- 输入区 -->
    <div class="glass-card" style="margin-bottom: 24px;">
      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
        <span style="font-weight: 600;">输入 OCR 文本</span>
        <el-button size="small" @click="loadFromHistory" :loading="loadingHistory">
          <el-icon><Clock /></el-icon> 从历史记录加载
        </el-button>
      </div>
      <el-input
        v-model="inputText"
        type="textarea"
        :rows="6"
        placeholder="请在此输入 OCR 识别结果，或从历史记录中加载..."
        style="font-size: 14px;"
      />
      <div style="margin-top: 8px; color: var(--text-secondary); font-size: 12px;">
        已输入 {{ inputText.length }} 字
      </div>
    </div>

    <!-- AI 功能标签 -->
    <el-tabs v-model="aiTab" type="border-card" class="glass-tabs">
      <!-- OCR 纠错 -->
      <el-tab-pane label="OCR 纠错" name="correct">
        <div class="glass-card">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
            <span style="font-weight: 600; color: var(--accent);">
              <el-icon><Edit /></el-icon> OCR 文本纠错
            </span>
            <el-button type="primary" :loading="aiLoading" @click="doCorrect" :disabled="!inputText.trim()">
              开始纠错
            </el-button>
          </div>
          <div v-if="correctResult" class="result-panel">
            <div style="margin-bottom: 8px; color: var(--text-secondary); font-size: 12px;">
              Token 用量: {{ correctResult.usage?.total_tokens || '-' }}
            </div>
            <div class="result-text">{{ correctResult.content }}</div>
          </div>
          <div v-else style="color: var(--text-secondary); padding: 40px; text-align: center;">
            请先输入 OCR 文本，然后点击"开始纠错"
          </div>
        </div>
      </el-tab-pane>

      <!-- 内容总结 -->
      <el-tab-pane label="内容总结" name="summary">
        <div class="glass-card">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
            <span style="font-weight: 600; color: var(--accent);">
              <el-icon><DocumentChecked /></el-icon> 内容总结
            </span>
            <div style="display: flex; align-items: center; gap: 12px;">
              <span style="font-size: 13px; color: var(--text-secondary);">字数限制:</span>
              <el-input-number v-model="summaryLength" :min="50" :max="1000" :step="50" size="small" />
              <el-button type="primary" :loading="aiLoading" @click="doSummary" :disabled="!inputText.trim()">
                开始总结
              </el-button>
            </div>
          </div>
          <div v-if="summaryResult" class="result-panel">
            <div style="margin-bottom: 8px; color: var(--text-secondary); font-size: 12px;">
              Token 用量: {{ summaryResult.usage?.total_tokens || '-' }}
            </div>
            <div class="result-text">{{ summaryResult.content }}</div>
          </div>
          <div v-else style="color: var(--text-secondary); padding: 40px; text-align: center;">
            输入文本后点击"开始总结"
          </div>
        </div>
      </el-tab-pane>

      <!-- AI 表格提取 -->
      <el-tab-pane label="表格提取" name="table">
        <div class="glass-card">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
            <span style="font-weight: 600; color: var(--accent);">
              <el-icon><Grid /></el-icon> AI 表格提取
            </span>
            <el-button type="primary" :loading="aiLoading" @click="doExtractTable" :disabled="!inputText.trim()">
              提取表格
            </el-button>
          </div>
          <div v-if="tableAIResult" class="result-panel">
            <div v-if="tableAIResult.parsed?.markdown" v-html="renderMarkdown(tableAIResult.parsed.markdown)" class="markdown-table-wrapper"></div>
            <div v-if="tableAIResult.parsed?.json_table" style="margin-top: 16px;">
              <el-collapse>
                <el-collapse-item title="查看 JSON 数据" name="json">
                  <pre class="code-block">{{ JSON.stringify(tableAIResult.parsed.json_table, null, 2) }}</pre>
                </el-collapse-item>
              </el-collapse>
            </div>
          </div>
          <div v-else style="color: var(--text-secondary); padding: 40px; text-align: center;">
            输入包含表格的文本后点击"提取表格"
          </div>
        </div>
      </el-tab-pane>

      <!-- JSON 结构化 -->
      <el-tab-pane label="JSON 结构化" name="json">
        <div class="glass-card">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
            <span style="font-weight: 600; color: var(--accent);">
              <el-icon><DataAnalysis /></el-icon> JSON 结构化
            </span>
            <div style="display: flex; align-items: center; gap: 12px;">
              <el-input v-model="schemaHint" placeholder="Schema提示（可选）" size="small" style="width: 200px;" />
              <el-button type="primary" :loading="aiLoading" @click="doJSONStructure" :disabled="!inputText.trim()">
                转 JSON
              </el-button>
            </div>
          </div>
          <div v-if="jsonResult?.json_data" class="result-panel">
            <pre class="code-block">{{ JSON.stringify(jsonResult.json_data, null, 2) }}</pre>
          </div>
          <div v-else style="color: var(--text-secondary); padding: 40px; text-align: center;">
            输入文本后点击"转 JSON"
          </div>
        </div>
      </el-tab-pane>

      <!-- AI 问答 -->
      <el-tab-pane label="AI 问答" name="chat">
        <div class="glass-card">
          <div style="font-weight: 600; color: var(--accent); margin-bottom: 16px;">
            <el-icon><ChatDotRound /></el-icon> 基于文档的 AI 问答
          </div>
          <div class="chat-messages" ref="chatContainer">
            <div v-if="chatMessages.length === 0" style="color: var(--text-secondary); text-align: center; padding: 40px;">
              基于 OCR 文本与 AI 对话，请先输入文档内容并在下方提问
            </div>
            <div
              v-for="(msg, idx) in chatMessages"
              :key="idx"
              :class="['chat-msg', msg.role === 'user' ? 'chat-user' : 'chat-assistant']"
            >
              <div class="chat-role">{{ msg.role === 'user' ? '你' : 'AI' }}</div>
              <div class="chat-content" v-html="renderMarkdown(msg.content)"></div>
            </div>
          </div>
          <div style="display: flex; gap: 12px; margin-top: 16px;">
            <el-input
              v-model="chatQuestion"
              placeholder="基于文档内容提问..."
              @keyup.enter="doChat"
              :disabled="!inputText.trim()"
              size="large"
            />
            <el-button type="primary" :loading="aiLoading" @click="doChat" :disabled="!chatQuestion.trim()" size="large">
              发送
            </el-button>
          </div>
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import { aiAPI, historyAPI } from '@/api'
import { ElMessage } from 'element-plus'
import { marked } from 'marked'

const inputText = ref('')
const aiTab = ref('correct')
const aiLoading = ref(false)
const loadingHistory = ref(false)

// OCR 纠错
const correctResult = ref(null)
// 内容总结
const summaryResult = ref(null)
const summaryLength = ref(200)
// 表格提取
const tableAIResult = ref(null)
// JSON 结构化
const jsonResult = ref(null)
const schemaHint = ref('')
// AI 问答
const chatQuestion = ref('')
const chatMessages = ref([])
const chatContainer = ref(null)

function renderMarkdown(md) {
  if (!md) return ''
  return marked.parse(md)
}

async function loadFromHistory() {
  loadingHistory.value = true
  try {
    const res = await historyAPI.getList({ page: 1, page_size: 10 })
    if (res.data?.length > 0) {
      // 自动选择最近一条成功记录
      const latest = res.data.find(r => r.status === 'success' && r.result_content)
      if (latest) {
        inputText.value = latest.result_content
        ElMessage.success(`已加载: ${latest.original_name}`)
      } else {
        ElMessage.warning('没有找到包含内容的记录')
      }
    } else {
      ElMessage.warning('暂无历史记录')
    }
  } catch (e) {
    ElMessage.error('加载历史记录失败')
  } finally {
    loadingHistory.value = false
  }
}

async function doCorrect() {
  aiLoading.value = true
  try {
    const res = await aiAPI.correct(inputText.value)
    if (res.success) {
      correctResult.value = res.data
      ElMessage.success('纠错完成')
    } else {
      ElMessage.error(res.data?.error || '纠错失败')
    }
  } catch (e) {
    ElMessage.error('请求失败')
  } finally {
    aiLoading.value = false
  }
}

async function doSummary() {
  aiLoading.value = true
  try {
    const res = await aiAPI.summary(inputText.value, summaryLength.value)
    if (res.success) {
      summaryResult.value = res.data
      ElMessage.success('总结完成')
    } else {
      ElMessage.error(res.data?.error || '总结失败')
    }
  } catch (e) {
    ElMessage.error('请求失败')
  } finally {
    aiLoading.value = false
  }
}

async function doExtractTable() {
  aiLoading.value = true
  try {
    const res = await aiAPI.extractTable(inputText.value)
    if (res.success) {
      tableAIResult.value = res.data
      ElMessage.success('表格提取完成')
    } else {
      ElMessage.error(res.data?.error || '提取失败')
    }
  } catch (e) {
    ElMessage.error('请求失败')
  } finally {
    aiLoading.value = false
  }
}

async function doJSONStructure() {
  aiLoading.value = true
  try {
    const res = await aiAPI.toJSON(inputText.value, schemaHint.value)
    if (res.success) {
      jsonResult.value = res.data
      ElMessage.success('JSON 结构化完成')
    } else {
      ElMessage.error(res.data?.error || '结构化失败')
    }
  } catch (e) {
    ElMessage.error('请求失败')
  } finally {
    aiLoading.value = false
  }
}

async function doChat() {
  if (!chatQuestion.value.trim()) return
  const question = chatQuestion.value
  chatMessages.value.push({ role: 'user', content: question })
  chatQuestion.value = ''

  aiLoading.value = true
  try {
    // 构建历史消息
    const history = chatMessages.value.slice(0, -1).map(m => ({
      role: m.role,
      content: m.content,
    }))

    const res = await aiAPI.chat(inputText.value, question, history)
    if (res.success) {
      chatMessages.value.push({ role: 'assistant', content: res.data.content })
    } else {
      chatMessages.value.push({ role: 'assistant', content: '抱歉，请求失败: ' + (res.data?.error || '未知错误') })
    }
  } catch (e) {
    chatMessages.value.push({ role: 'assistant', content: '网络请求失败，请检查 API 配置' })
  } finally {
    aiLoading.value = false
    await nextTick()
    if (chatContainer.value) {
      chatContainer.value.scrollTop = chatContainer.value.scrollHeight
    }
  }
}
</script>

<style scoped>
.chat-messages {
  max-height: 400px;
  overflow-y: auto;
  padding: 16px;
  background: rgba(0, 0, 0, 0.2);
  border-radius: 12px;
  margin-bottom: 16px;
}

.chat-msg {
  margin-bottom: 16px;
  padding: 12px 16px;
  border-radius: 12px;
}

.chat-user {
  background: rgba(64, 158, 255, 0.1);
  margin-left: 40px;
}

.chat-assistant {
  background: rgba(255, 255, 255, 0.05);
  margin-right: 40px;
}

.chat-role {
  font-size: 12px;
  font-weight: 600;
  color: var(--accent);
  margin-bottom: 4px;
}

.chat-content {
  font-size: 14px;
  line-height: 1.6;
}

.glass-tabs {
  background: var(--bg-card);
  border: 1px solid var(--border-glass);
  border-radius: 16px;
  overflow: hidden;
}
</style>
