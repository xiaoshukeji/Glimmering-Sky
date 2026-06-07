<template>
  <div class="dashboard fade-in-up">
    <div class="page-title">
      <el-icon :size="28"><DataBoard /></el-icon>
      <span>首页概览</span>
    </div>

    <!-- 统计卡片 -->
    <el-row :gutter="20" style="margin-bottom: 24px;">
      <el-col :xs="24" :sm="8" style="margin-bottom: 16px;">
        <div class="stat-card">
          <div class="stat-number">{{ stats.total_ocr }}</div>
          <div class="stat-label">累计 OCR 次数</div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="8" style="margin-bottom: 16px;">
        <div class="stat-card">
          <div class="stat-number">{{ stats.today_ocr }}</div>
          <div class="stat-label">今日识别量</div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="8" style="margin-bottom: 16px;">
        <div class="stat-card">
          <div class="stat-number">v2.0</div>
          <div class="stat-label">桌面版</div>
        </div>
      </el-col>
    </el-row>

    <!-- 快速入口 -->
    <div class="glass-card" style="margin-bottom: 24px;">
      <h3 style="margin-bottom: 20px; color: var(--text-primary);">快速操作</h3>
      <el-row :gutter="16">
        <el-col :xs="12" :sm="4" v-for="action in quickActions" :key="action.label" style="margin-bottom: 12px;">
          <el-button
            :type="action.type"
            :icon="action.icon"
            size="large"
            @click="$router.push(action.path)"
            style="width: 100%; height: 80px;"
          >
            <div style="display: flex; flex-direction: column; align-items: center; gap: 4px;">
              <span style="font-size: 16px;">{{ action.label }}</span>
              <span style="font-size: 12px; opacity: 0.7;">{{ action.desc }}</span>
            </div>
          </el-button>
        </el-col>
      </el-row>
    </div>

    <!-- 最近记录 -->
    <div class="glass-card">
      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
        <h3 style="color: var(--text-primary);">最近识别记录</h3>
        <el-button type="primary" text @click="$router.push('/history')">
          查看全部 <el-icon><ArrowRight /></el-icon>
        </el-button>
      </div>
      <el-table
        :data="recentRecords"
        style="width: 100%"
        v-loading="loading"
        empty-text="暂无识别记录"
        :header-cell-style="{ background: 'rgba(64,158,255,0.05)', color: '#e5e7eb' }"
        :cell-style="{ background: 'transparent', color: '#e5e7eb' }"
      >
        <el-table-column prop="original_name" label="文件名" min-width="180" show-overflow-tooltip />
        <el-table-column prop="file_type" label="类型" width="80">
          <template #default="{ row }">
            <el-tag :type="row.file_type === 'pdf' ? 'danger' : 'primary'" size="small">
              {{ row.file_type.toUpperCase() }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="processing_time" label="耗时" width="100">
          <template #default="{ row }">{{ row.processing_time }}s</template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'success' ? 'success' : 'danger'" size="small">
              {{ row.status === 'success' ? '成功' : '失败' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="时间" width="180">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { statsAPI, historyAPI } from '@/api'

const stats = reactive({ total_ocr: 0, today_ocr: 0 })
const recentRecords = ref([])
const loading = ref(false)

const quickActions = [
  { label: 'OCR 识别', desc: '图片/PDF', icon: 'Document', type: 'primary', path: '/ocr' },
  { label: 'AI 增强', desc: '智能处理', icon: 'MagicStick', type: 'success', path: '/ai' },
  { label: 'AI 纠错', desc: '文本修正', icon: 'Edit', type: 'warning', path: '/ai?tab=correct' },
  { label: '历史记录', desc: '查看导出', icon: 'Clock', type: 'info', path: '/history' },
  { label: 'AI 问答', desc: '文档对话', icon: 'ChatDotRound', type: 'danger', path: '/ai?tab=chat' },
]

function formatTime(t) {
  if (!t) return '-'
  return new Date(t).toLocaleString('zh-CN')
}

async function loadData() {
  try {
    const res = await statsAPI.get()
    if (res.stats) Object.assign(stats, res.stats)
  } catch (e) {
    console.error('加载统计数据失败:', e)
  }

  loading.value = true
  try {
    const res = await historyAPI.getList({ page: 1, page_size: 5 })
    recentRecords.value = res.data || []
  } catch (e) {
    console.error('加载历史记录失败:', e)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadData()
})
</script>
