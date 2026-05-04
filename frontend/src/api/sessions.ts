/**
 * 会话相关 API
 */
import api from './axios'
import type { ChatMessage } from './chat'

export interface Session {
  id: string
  title: string
  message_count: number
  created_at: string
  updated_at: string
}

export interface SessionListResponse {
  total: number
  sessions: Session[]
}

export interface SessionMessagesResponse {
  session_id: string
  title: string
  messages: ChatMessage[]
}

/**
 * 获取会话列表
 */
export async function getSessionList(): Promise<SessionListResponse> {
  return api.get('/sessions/list')
}

/**
 * 获取单个会话
 */
export async function getSession(sessionId: string): Promise<Session> {
  return api.get(`/sessions/${sessionId}`)
}

/**
 * 获取会话消息
 */
export async function getSessionMessages(sessionId: string): Promise<SessionMessagesResponse> {
  return api.get(`/sessions/${sessionId}/messages`)
}

/**
 * 创建新会话
 */
export async function createSession(title?: string): Promise<Session> {
  return api.post('/sessions/create', { title })
}

/**
 * 更新会话标题
 */
export async function updateSessionTitle(sessionId: string, title: string): Promise<{ success: boolean; title: string }> {
  return api.put(`/sessions/${sessionId}/title?title=${encodeURIComponent(title)}`)
}

/**
 * 删除会话
 */
export async function deleteSession(sessionId: string): Promise<{ success: boolean; message: string }> {
  return api.delete(`/sessions/${sessionId}`)
}
