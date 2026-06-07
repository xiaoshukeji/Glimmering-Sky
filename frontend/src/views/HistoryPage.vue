<template>
  <div class="history-page fade-in-up">
    <div class="page-title" style="display: flex; justify-content: space-between; align-items: center;">
      <div style="display: flex; align-items: center; gap: 12px;">
        <el-icon :size="28"><Clock /></el-icon>
        <span>历史记录</span>
      </div>
      <div style="display: flex; gap: 8px;">
        <el-button
          type="danger"
          size="small"
          :disabled="selectedIds.length === 0"
          @click="batchDelete"
        >
          批量删除 ({{ selectedIds.length }})
        </el-button>
        <el-button type="success" size="small" @click="exportCSV">
          <el-icon><Download /></el-icon> 导出 CSV
        </el-button>
      </div>
    </div>

    <!-- 搜索过滤 -->
    <div class="glass-card" style="margin-bottom: 16px; padding: 16px 24px;">
      <el-row :gutter="16" align="middle">
        <el-col :xs="24" :sm="8">
          <el-input
            v-model="searchKeyword"
            placeholder="搜索文件名..."
            clearable
            @clear="loadHistory"
            @keyup.enter="loadHistory"
            prefix-icon="Search"
          />
        </el-col>
        <el-col :xs="24" :sm="4">
          <el-select v-model="filterType" placeholder="文件类型" clearable @change="loadHistory" style="width: 100%;">
            <el-option label="全部" value="" />
            <el-option label="图片" value="image" />
            <el-option label="PDF" value="pdf" />
          </el-select>
        </el-col>
        <el-col :xs="24" :sm="4">
          <el-button type="primary" @click="loadHistory">
            <el-icon><Search /></el-icon> 搜索
          </el-button>
        </el-col>
      </el-row>
    </div>

    <!-- 记录列表 -->
    <div class="glass-card">
      <el-table
        ref="tableRef"
        :data="records"
        v-loading="loading"
        empty-text="暂无识别记录"
        @selection-change="handleSelectionChange"
        style="width: 100%"
        :header-cell-style="{ background: 'rgba(64,158,255,0.05)', color: '#e5e7eb' }"
        :cell-style="{ background: 'transparent', color: '#e5e7eb' }"
      >
        <el-table-column type="selection" width="50" />
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="original_name" label="文件名" min-width="180" show-overflow-tooltip />
        <el-table-column prop="file_type" label="类型" width="80">
          <template #default="{ row }">
            <el-tag :type="row.file_type === 'pdf' ? 'danger' : 'primary'" size="small">
              {{ row.file_type.toUpperCase() }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="file_size" label="大小(KB)" width="90">
          <template #default="{ row }">{{ row.file_size }}KB</template>
        </el-table-column>
        <el-table-column prop="page_count" label="页数" width="60" />
        <el-table-column prop="processing_time" label="耗时" width="80">
          <template #default="{ row }">{{ row.processing_time }}s</template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 'success' ? 'success' : 'danger'" size="small">
              {{ row.status === 'success' ? '成功' : '失败' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="时间" width="170">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="160" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="primary" link @click="viewDetail(row)">
              查看
            </el-button>
            <el-button size="small" type="danger" link @click="deleteRecord(row.id)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div style="display: flex; justify-content: center; margin-top: 16px;">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="total"
          layout="total, sizes, prev, pager, next"
          @size-change="loadHistory"
          @current-change="loadHistory"
        />
      </div>
    </div>

    <!-- 详情对话框 -->
    <el-dialog v-model="detailVisible" title="识别详情" width="80%" top="5vh">
      <template v-if="currentDetail">
        <el-descriptions :column="2" border size="small">
          <el-descriptions-item label="文件名">{{ currentDetail.original_name }}</el-descriptions-item>
          <el-descriptions-item label="类型">
            <el-tag :type="currentDetail.file_type === 'pdf' ? 'danger' : 'primary'" size="small">
              {{ currentDetail.file_type.toUpperCase() }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="文件大小">{{ currentDetail.file_size }}KB</el-descriptions-item>
          <el-descriptions-item label="页数">{{ currentDetail.page_count }}</el-descriptions-item>
          <el-descriptions-item label="处理耗时">{{ currentDetail.processing_time }}秒</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="currentDetail.status === 'success' ? 'success' : 'danger'" size="small">
              {{ currentDetail.status === 'success' ? '成功' : '失败' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="时间">{{ formatTime(currentDetail.created_at) }}</el-descriptions-item>
          <el-descriptions-item label="用户">{{ currentDetail.username }}</el-descriptions-item>
        </el-descriptions>
        <div v-if="currentDetail.result_content" style="margin-top: 16px;">
          <h4 style="margin-bottom: 8px; color: var(--accent);">识别内容</h4>
          <div class="result-panel" style="max-height: 400px;">{{ currentDetail.result_content }}</div>
        </div>
        <div v-if="currentDetail.result_table" style="margin-top: 16px;">
          <h4 style="margin-bottom: 8px; color: var(--accent);">表格结果</h4>
          <div class="result-panel" style="max-height: 400px;">{{ currentDetail.result_table }}</div>
        </div>
        <div v-if="currentDetail.error_message" style="margin-top: 16px;">
          <h4 style="margin-bottom: 8px; color: var(--danger);">错误信息</h4>
          <div class="result-panel" style="color: var(--danger);">{{ currentDetail.error_message }}</div>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { historyAPI } from '@/api'
import { ElMessage, ElMessageBox } from 'element-plus'

const records = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)
const searchKeyword = ref('')
const filterType = ref('')
const selectedIds = ref([])

const detailVisible = ref(false)
const currentDetail = ref(null)
const tableRef = ref(null)

function formatTime(t) {
  if (!t) return '-'
  return new Date(t).toLocaleString('zh-CN')
}

function handleSelectionChange(selection) {
  selectedIds.value = selection.map(s => s.id)
}

async function loadHistory() {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value,
    }
    if (searchKeyword.value) params.keyword = searchKeyword.value
    if (filterType.value) params.file_type = filterType.value

    const res = await historyAPI.getList(params)
    records.value = res.data || []
    total.value = res.pagination?.total || 0
  } catch (e) {
    ElMessage.error('加载历史记录失败')
  } finally {
    loading.value = false
  }
}

async function deleteRecord(id) {
  try {
    await ElMessageBox.confirm('确定要删除此记录吗？', '确认删除', {
      type: 'warning',
    })
    await historyAPI.delete(id)
    ElMessage.success('已删除')
    await loadHistory()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('删除失败')
  }
}

async function batchDelete() {
  if (selectedIds.value.length === 0) return
  try {
    await ElMessageBox.confirm(
      `确定要删除选中的 ${selectedIds.value.length} 条记录吗？`,
      '批量删除',
      { type: 'warning' }
    )
    await historyAPI.batchDelete(selectedIds.value)
    ElMessage.success(`已删除 ${selectedIds.value.length} 条记录`)
    selectedIds.value = []
    await loadHistory()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('批量删除失败')
  }
}

async function exportCSV() {
  try {
    const res = await historyAPI.exportCSV()
    const blob = new Blob([res], { type: 'text/csv' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `ocr_history_${new Date().toISOString().slice(0, 10)}.csv`
    a.click()
    URL.revokeObjectURL(url)
    ElMessage.success('导出成功')
  } catch (e) {
    ElMessage.error('导出失败')
  }
}

function viewDetail(row) {
  currentDetail.value = row
  detailVisible.value = true
}

onMounted(() => {
  loadHistory()
})
</script>
