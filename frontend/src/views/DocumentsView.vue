<template>
  <div class="documents-container">
    <!-- 顶部导航 -->
    <header class="header">
      <div class="header-left">
        <el-button @click="$router.push('/chat')">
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

    <!-- 文档列表 -->
    <div class="document-list">
      <el-table
        v-loading="documentStore.loading"
        :data="documentStore.documents"
        stripe
        style="width: 100%"
      >
        <el-table-column prop="filename" label="文件名" min-width="200">
          <template #default="{ row }">
            <div class="file-name">
              <el-icon size="20">
                <component :is="getFileIcon(row.file_type)" />
              </el-icon>
              <span>{{ row.filename }}</span>
            </div>
          </template>
        </el-table-column>

        <el-table-column prop="file_type" label="类型" width="100">
          <template #default="{ row }">
            <el-tag :type="getFileTypeTag(row.file_type)">{{ row.file_type.toUpperCase() }}</el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="file_size" label="大小" width="120">
          <template #default="{ row }">
            {{ formatFileSize(row.file_size) }}
          </template>
        </el-table-column>

        <el-table-column prop="status" label="状态" width="120">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="chunk_count" label="块数" width="100" />

        <el-table-column prop="created_at" label="上传时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>

        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-button
              type="danger"
              size="small"
              @click="handleDelete(row)"
              :disabled="row.status === 'processing'"
            >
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
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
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
  Delete
} from '@element-plus/icons-vue'

const documentStore = useDocumentStore()

const uploadDialogVisible = ref(false)
const uploadRef = ref()
const selectedFiles = ref<UploadFile[]>([])

// 获取文件图标
function getFileIcon(fileType: string) {
  return Document
}

// 获取文件类型标签颜色
function getFileTypeTag(fileType: string): '' | 'success' | 'warning' | 'info' | 'danger' {
  const tagMap: Record<string, '' | 'success' | 'warning' | 'info' | 'danger'> = {
    pdf: 'danger',
    word: 'primary',
    txt: 'info',
    markdown: 'success'
  }
  return tagMap[fileType] || ''
}

// 获取状态类型
function getStatusType(status: string): '' | 'success' | 'warning' | 'info' | 'danger' {
  const typeMap: Record<string, '' | 'success' | 'warning' | 'info' | 'danger'> = {
    ready: 'success',
    processing: 'warning',
    uploading: 'info',
    failed: 'danger'
  }
  return typeMap[status] || ''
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

.document-list {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
}

.file-name {
  display: flex;
  align-items: center;
  gap: 8px;
}

.upload-area {
  width: 100%;
}

.el-icon--upload {
  font-size: 67px;
  color: #c0c4cc;
  margin-bottom: 16px;
}
</style>
