<template>
  <div class="documents-container">
    <!-- 顶部导航 -->
    <header class="header">
      <div class="header-left">
        <el-button @click="router.push('/chat')">
          <el-icon><ArrowLeft /></el-icon>
          返回聊天
        </el-button>
        <h1>文档管理</h1>
      </div>
      <div class="header-right">
        <el-button type="primary" @click="handleUpload">
          <el-icon><Upload /></el-icon>
          上传文档
        </el-button>
      </div>
    </header>

    <!-- 统计卡片 -->
    <div class="stats-cards">
      <el-card class="stat-card">
        <div class="stat-icon"><el-icon size="32" color="#409eff"><Document /></el-icon></div>
        <div class="stat-content">
          <div class="stat-value">{{ documentStore.stats.total_documents }}</div>
          <div class="stat-label">文档总数</div>
        </div>
      </el-card>
      <el-card class="stat-card">
        <div class="stat-icon"><el-icon size="32" color="#67c23a"><Collection /></el-icon></div>
        <div class="stat-content">
          <div class="stat-value">{{ documentStore.stats.total_chunks }}</div>
          <div class="stat-label">文档块数</div>
        </div>
      </el-card>
      <el-card class="stat-card">
        <div class="stat-icon"><el-icon size="32" color="#e6a23c"><Box /></el-icon></div>
        <div class="stat-content">
          <div class="stat-value">{{ documentStore.stats.vector_count }}</div>
          <div class="stat-label">向量数量</div>
        </div>
      </el-card>
    </div>

    <!-- 上传进度 -->
    <div v-if="documentStore.uploading" class="upload-progress">
      <el-progress
        :percentage="documentStore.uploadProgress"
        :stroke-width="8"
        status="success"
      />
      <span>正在上传和处理文档...</span>
    </div>

    <!-- 搜索和过滤区域 -->
    <div class="filter-bar">
      <div class="filter-left">
        <el-input
          v-model="searchQuery"
          placeholder="搜索文件名..."
          clearable
          class="search-input"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-select
          v-model="statusFilter"
          placeholder="筛选状态"
          clearable
          class="status-select"
        >
          <el-option label="全部" value="" />
          <el-option label="就绪" value="ready" />
          <el-option label="处理中" value="processing" />
          <el-option label="上传中" value="uploading" />
          <el-option label="失败" value="failed" />
        </el-select>
        <el-select
          v-model="typeFilter"
          placeholder="筛选类型"
          clearable
          class="type-select"
        >
          <el-option label="全部" value="" />
          <el-option label="PDF" value="pdf" />
          <el-option label="Word" value="word" />
          <el-option label="TXT" value="txt" />
          <el-option label="Markdown" value="markdown" />
        </el-select>
      </div>
      <div class="filter-right">
        <span class="result-count">共 {{ filteredDocuments.length }} 个文档</span>
        <el-button text @click="clearFilters" v-if="hasActiveFilters">
          <el-icon><RefreshLeft /></el-icon>
          清空筛选
        </el-button>
      </div>
    </div>

    <!-- 文档列表 -->
    <div class="document-list">
      <el-table
        v-loading="documentStore.loading"
        :data="filteredDocuments"
        stripe
        style="width: 100%"
        @row-click="handleRowClick"
        class="document-table"
        :row-class-name="getRowClassName"
      >
        <el-table-column prop="filename" label="文件名" min-width="220">
          <template #default="{ row }">
            <div class="file-name">
              <el-icon size="20" :color="getFileIconColor(row.file_type)">
                <component :is="getFileIcon(row.file_type)" />
              </el-icon>
              <span class="file-name-text">{{ row.filename }}</span>
              <el-icon class="preview-icon"><View /></el-icon>
            </div>
          </template>
        </el-table-column>

        <el-table-column prop="file_type" label="类型" width="100">
          <template #default="{ row }">
            <el-tag :type="getFileTypeTag(row.file_type)" size="small">{{ row.file_type.toUpperCase() }}</el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="file_size" label="大小" width="120">
          <template #default="{ row }">
            {{ formatFileSize(row.file_size) }}
          </template>
        </el-table-column>

        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="chunk_count" label="块数" width="80" align="center" />

        <el-table-column prop="created_at" label="上传时间" width="160">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>

        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-button
              type="danger"
              size="small"
              text
              @click.stop="handleDelete(row)"
              :disabled="row.status === 'processing'"
            >
              <el-icon><Delete /></el-icon>
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 空状态 -->
      <el-empty
        v-if="!documentStore.loading && documentStore.documents.length === 0"
        description="暂无文档，请上传文档开始使用"
      >
        <el-button type="primary" @click="handleUpload">上传文档</el-button>
      </el-empty>
    </div>

    <!-- 上传对话框 -->
    <el-dialog
      v-model="uploadDialogVisible"
      title="上传文档"
      width="500px"
    >
      <el-upload
        ref="uploadRef"
        class="upload-area"
        drag
        :auto-upload="false"
        :limit="10"
        :on-change="handleFileChange"
        :on-remove="handleFileRemove"
        accept=".pdf,.doc,.docx,.txt,.md"
        multiple
      >
        <el-icon class="el-icon--upload"><upload-filled /></el-icon>
        <div class="el-upload__text">
          拖拽文件到此处，或 <em>点击上传</em>
        </div>
        <template #tip>
          <div class="el-upload__tip">
            支持 PDF、Word、TXT、Markdown 格式，单文件不超过 50MB
          </div>
        </template>
      </el-upload>

      <template #footer>
        <el-button @click="uploadDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleConfirmUpload" :loading="documentStore.uploading">
          开始上传
        </el-button>
      </template>
    </el-dialog>

    <!-- 文档预览抽屉 -->
    <el-drawer
      v-model="previewDrawerVisible"
      title="文档预览"
      size="500px"
      direction="rtl"
      @open="loadPreviewContent"
    >
      <template #header>
        <div class="preview-header">
          <span>文档预览</span>
        </div>
      </template>
      <div class="preview-content" v-if="previewDocument">
        <div class="preview-info">
          <el-descriptions :column="1" border>
            <el-descriptions-item label="文件名">{{ previewDocument.filename }}</el-descriptions-item>
            <el-descriptions-item label="类型">{{ previewDocument.file_type.toUpperCase() }}</el-descriptions-item>
            <el-descriptions-item label="大小">{{ formatFileSize(previewDocument.file_size) }}</el-descriptions-item>
            <el-descriptions-item label="块数">{{ previewDocument.chunk_count }}</el-descriptions-item>
            <el-descriptions-item label="上传时间">{{ formatDate(previewDocument.created_at) }}</el-descriptions-item>
          </el-descriptions>
        </div>
        <div class="preview-divider"></div>
        <div class="preview-section">
          <h4>文档内容片段</h4>
          <div class="preview-loading" v-if="previewLoading">
            <el-icon class="is-loading"><Loading /></el-icon>
            加载中...
          </div>
          <div class="preview-chunks" v-else>
            <div
              v-for="(chunk, index) in previewChunks"
              :key="index"
              class="chunk-item"
            >
              <div class="chunk-header">
                <span class="chunk-label">片段 {{ index + 1 }}</span>
                <span class="chunk-index">索引: {{ chunk.chunk_index }}</span>
              </div>
              <div class="chunk-content">{{ chunk.content }}</div>
            </div>
            <el-empty v-if="previewChunks.length === 0" description="暂无内容" />
          </div>
        </div>
      </div>
    </el-drawer>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useDocumentStore } from '@/stores/documents'
import type { UploadFile } from 'element-plus'
import {
  ArrowLeft,
  Upload,
  Document,
  Collection,
  Box,
  UploadFilled,
  Delete,
  Search,
  RefreshLeft,
  View,
  Files,
  Reading,
  Loading
} from '@element-plus/icons-vue'

const router = useRouter()
const documentStore = useDocumentStore()

// 暴露 router 到模板
defineExpose({ router })

const uploadDialogVisible = ref(false)
const uploadRef = ref()
const selectedFiles = ref<UploadFile[]>([])
const searchQuery = ref('')
const statusFilter = ref('')
const typeFilter = ref('')
const previewDocumentId = ref<string | null>(null)
const previewDrawerVisible = ref(false)
const previewLoading = ref(false)
const previewChunks = ref<Array<{chunk_index: number; content: string}>>([])

// 预览的文档
const previewDocument = computed(() => {
  if (!previewDocumentId.value) return null
  return documentStore.documents.find(doc => doc.id === previewDocumentId.value)
})

// 监听抽屉可见性
watch(previewDrawerVisible, (visible) => {
  if (visible) {
    loadPreviewContent()
  } else {
    previewChunks.value = []
  }
})

// 加载预览内容
async function loadPreviewContent() {
  if (!previewDocumentId.value) return
  previewLoading.value = true
  try {
    const response = await fetch(`/api/documents/${previewDocumentId.value}/content`)
    if (response.ok) {
      const data = await response.json()
      previewChunks.value = data.chunks || []
    } else {
      previewChunks.value = []
    }
  } catch (error) {
    console.error('加载预览失败:', error)
    previewChunks.value = []
  } finally {
    previewLoading.value = false
  }
}

// 过滤后的文档列表
const filteredDocuments = computed(() => {
  let result = documentStore.documents

  // 按文件名搜索
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    result = result.filter(doc =>
      doc.filename.toLowerCase().includes(query)
    )
  }

  // 按状态筛选
  if (statusFilter.value) {
    result = result.filter(doc => doc.status === statusFilter.value)
  }

  // 按类型筛选
  if (typeFilter.value) {
    result = result.filter(doc => doc.file_type === typeFilter.value)
  }

  return result
})

// 是否有激活的筛选条件
const hasActiveFilters = computed(() => {
  return searchQuery.value || statusFilter.value || typeFilter.value
})

// 清空筛选条件
function clearFilters() {
  searchQuery.value = ''
  statusFilter.value = ''
  typeFilter.value = ''
}

// 行点击事件
function handleRowClick(row: any) {
  if (row.status === 'ready') {
    previewDocumentId.value = row.id
    previewDrawerVisible.value = true
  }
}

// 获取行样式类名
function getRowClassName({ row }: { row: any }) {
  return row.status === 'ready' ? 'previewable-row' : ''
}

// 获取文件图标
function getFileIcon(fileType: string) {
  const iconMap: Record<string, any> = {
    pdf: Document,
    word: Files,
    txt: Reading,
    markdown: Reading
  }
  return iconMap[fileType] || Document
}

// 获取文件图标颜色
function getFileIconColor(fileType: string): string {
  const colorMap: Record<string, string> = {
    pdf: '#e53935',
    word: '#2196f3',
    txt: '#757575',
    markdown: '#43a047'
  }
  return colorMap[fileType] || '#409eff'
}

// 获取文件类型标签颜色
function getFileTypeTag(fileType: string): 'primary' | 'success' | 'warning' | 'info' | 'danger' {
  const tagMap: Record<string, 'primary' | 'success' | 'warning' | 'info' | 'danger'> = {
    pdf: 'danger',
    word: 'primary',
    txt: 'info',
    markdown: 'success'
  }
  return tagMap[fileType] || 'info'
}

// 获取状态类型
function getStatusType(status: string): 'success' | 'warning' | 'info' | 'danger' {
  const typeMap: Record<string, 'success' | 'warning' | 'info' | 'danger'> = {
    ready: 'success',
    processing: 'warning',
    uploading: 'info',
    failed: 'danger'
  }
  return typeMap[status] || 'info'
}

// 获取状态文本
function getStatusText(status: string): string {
  const textMap: Record<string, string> = {
    ready: '就绪',
    processing: '处理中',
    uploading: '上传中',
    failed: '失败'
  }
  return textMap[status] || status
}

// 格式化文件大小
function formatFileSize(bytes: number): string {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i]
}

// 格式化日期
function formatDate(dateStr: string): string {
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

// 打开上传对话框
function handleUpload() {
  selectedFiles.value = []
  uploadDialogVisible.value = true
}

// 文件变化
function handleFileChange(file: UploadFile) {
  selectedFiles.value.push(file)
}

// 文件移除
function handleFileRemove(file: UploadFile) {
  selectedFiles.value = selectedFiles.value.filter(f => f.uid !== file.uid)
}

// 确认上传
async function handleConfirmUpload() {
  if (selectedFiles.value.length === 0) {
    ElMessage.warning('请选择文件')
    return
  }

  uploadDialogVisible.value = false

  for (const file of selectedFiles.value) {
    if (file.raw) {
      try {
        await documentStore.upload(file.raw)
        ElMessage.success(`${file.name} 上传成功`)
      } catch (error) {
        ElMessage.error(`${file.name} 上传失败`)
      }
    }
  }

  selectedFiles.value = []
}

// 删除文档
async function handleDelete(row: any) {
  try {
    await ElMessageBox.confirm(
      `确定要删除文档 ${row.filename} 吗？`,
      '删除确认',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    await documentStore.remove(row.id)
  } catch {
    // 取消删除
  }
}

onMounted(() => {
  documentStore.init()
})
</script>

<style scoped>
.documents-container {
  min-height: 100vh;
  background: #f5f7fa;
  padding: 20px;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.header-left h1 {
  margin: 0;
  font-size: 24px;
  color: #303133;
}

.stats-cards {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  margin-bottom: 20px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 16px;
}

.stat-icon {
  width: 60px;
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f5f7fa;
  border-radius: 12px;
}

.stat-value {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
}

.upload-progress {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;
  padding: 16px;
  background: #fff;
  border-radius: 8px;
}

.upload-progress .el-progress {
  flex: 1;
}

/* 搜索和过滤栏 */
.filter-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  padding: 16px;
  background: #fff;
  border-radius: 8px;
}

.filter-left {
  display: flex;
  gap: 12px;
  align-items: center;
}

.search-input {
  width: 240px;
}

.status-select,
.type-select {
  width: 120px;
}

.filter-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.result-count {
  color: #909399;
  font-size: 14px;
}

.document-list {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
}

/* 可预览行的样式 */
:deep(.previewable-row) {
  cursor: pointer;
}

:deep(.previewable-row:hover) {
  background: #f5f7fa;
}

.file-name {
  display: flex;
  align-items: center;
  gap: 8px;
}

.file-name-text {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.preview-icon {
  opacity: 0;
  color: #409eff;
  transition: opacity 0.2s;
}

:deep(.previewable-row:hover) .preview-icon {
  opacity: 1;
}

.upload-area {
  width: 100%;
}

.el-icon--upload {
  font-size: 67px;
  color: #c0c4cc;
  margin-bottom: 16px;
}

/* 预览抽屉样式 */
.preview-header {
  font-size: 16px;
  font-weight: 500;
}

.preview-content {
  padding: 0 4px;
}

.preview-info {
  margin-bottom: 16px;
}

.preview-divider {
  height: 1px;
  background: #e4e7ed;
  margin: 16px 0;
}

.preview-section h4 {
  margin: 0 0 12px 0;
  font-size: 14px;
  color: #606266;
}

.preview-loading {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 40px;
  color: #909399;
}

.preview-chunks {
  max-height: calc(100vh - 400px);
  overflow-y: auto;
}

.chunk-item {
  margin-bottom: 16px;
  padding: 12px;
  background: #f5f7fa;
  border-radius: 8px;
  border-left: 3px solid #409eff;
}

.chunk-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.chunk-label {
  font-weight: 500;
  color: #303133;
  font-size: 13px;
}

.chunk-index {
  color: #909399;
  font-size: 12px;
}

.chunk-content {
  color: #606266;
  font-size: 13px;
  line-height: 1.6;
  max-height: 150px;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 6;
  -webkit-box-orient: vertical;
}
</style>
