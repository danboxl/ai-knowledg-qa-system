/**
 * 系统相关 API
 */
import api from './axios'

export interface HealthStatus {
  status: string
  version: string
  deepseek_connected: boolean
  chromadb_connected: boolean
}

export interface SystemStats {
  total_documents: number
  total_chunks: number
  total_sessions: number
}

/**
 * 健康检查
 */
export async function healthCheck(): Promise<HealthStatus> {
  return api.get('/health')
}

/**
 * 获取系统统计
 */
export async function getSystemStats(): Promise<SystemStats> {
  return api.get('/stats')
}
