/**
 * 文档状态管理
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import {
  getDocumentList,
  uploadDocument,
  deleteDocument,
  getDocumentStats,
  type Document,
  type DocumentStats
} from '@/api/documents'

export const useDocumentStore = defineStore('documents', () => {
  // 状态
  const documents = ref<Document[]>([])
  const loading = ref(false)
  const uploading = ref(false)
  const uploadProgress = ref(0)
  const stats = ref<DocumentStats>({
    total_documents: 0,
    total_chunks: 0,
    vector_count: 0
  })

  // 计算属性
  const readyDocuments = computed(() =>
    documents.value.filter(doc => doc.status === 'ready')
  )

  const hasDocuments = computed(() => documents.value.length > 0)

  // 获取文档列表
  async function fetchDocuments() {
    loading.value = true
    try {
      const response = await getDocumentList()
      documents.value = response.documents
    } catch (error: any) {
      ElMessage.error(error.message || '获取文档列表失败')
    } finally {
      loading.value = false
    }
  }

  // 获取统计信息
  async function fetchStats() {
    try {
      stats.value = await getDocumentStats()
    } catch (error) {
      console.error('获取统计失败:', error)
    }
  }

  // 上传文档
  async function upload(file: File) {
    uploading.value = true
    uploadProgress.value = 0

    try {
      const doc = await uploadDocument(file, (progress) => {
        uploadProgress.value = progress
      })
      documents.value.unshift(doc)
      await fetchStats()
      return doc
    } catch (error: any) {
      ElMessage.error(error.message || '上传失败')
      throw error
    } finally {
      uploading.value = false
      uploadProgress.value = 0
    }
  }

  // 删除文档
  async function remove(docId: string) {
    try {
      await deleteDocument(docId)
      documents.value = documents.value.filter(d => d.id !== docId)
      await fetchStats()
      ElMessage.success('删除成功')
    } catch (error: any) {
      ElMessage.error(error.message || '删除失败')
    }
  }

  // 初始化
  async function init() {
    await fetchDocuments()
    await fetchStats()
  }

  return {
    documents,
    loading,
    uploading,
    uploadProgress,
    stats,
    readyDocuments,
    hasDocuments,
    fetchDocuments,
    fetchStats,
    upload,
    remove,
    init
  }
})
