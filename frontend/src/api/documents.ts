/**
 * 文档相关 API
 */
import api from './axios'
import type { AxiosProgressEvent } from 'axios'

export interface Document {
  id: string
  filename: string
  file_type: string
  file_size: number
  status: string
  chunk_count: number
  created_at: string
  updated_at: string
}

export interface DocumentListResponse {
  total: number
  documents: Document[]
}

export interface DocumentStats {
  total_documents: number
  total_chunks: number
  vector_count: number
}

/**
 * 上传文档
 */
export async function uploadDocument(
  file: File,
  onProgress?: (progress: number) => void
): Promise<Document> {
  const formData = new FormData()
  formData.append('file', file)

  const response = await api.post<Document>(
    '/documents/upload',
    formData,
    {
      headers: {
        'Content-Type': 'multipart/form-data'
      },
      onUploadProgress: (progressEvent: AxiosProgressEvent) => {
        if (progressEvent.total && onProgress) {
          const percent = Math.round((progressEvent.loaded * 100) / progressEvent.total)
          onProgress(percent)
        }
      }
    }
  )
  return response.data
}

/**
 * 获取文档列表
 */
export async function getDocumentList(): Promise<DocumentListResponse> {
  return api.get('/documents/list')
}

/**
 * 获取单个文档
 */
export async function getDocument(docId: string): Promise<Document> {
  return api.get(`/documents/${docId}`)
}

/**
 * 删除文档
 */
export async function deleteDocument(docId: string): Promise<{ success: boolean; message: string }> {
  return api.delete(`/documents/${docId}`)
}

/**
 * 获取文档统计
 */
export async function getDocumentStats(): Promise<DocumentStats> {
  return api.get('/documents/stats/count')
}
