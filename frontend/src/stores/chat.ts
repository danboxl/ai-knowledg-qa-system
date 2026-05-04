/**
 * 聊天状态管理
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import {
  getSessionList,
  createSession,
  deleteSession,
  getSessionMessages,
  type Session,
  type ChatMessage
} from '@/api/sessions'
import { createStreamChat, type ChatSource } from '@/api/chat'

export interface ChatMessageItem extends ChatMessage {
  id: string
  sources: ChatSource[]
  loading?: boolean
  error?: string
}

export const useChatStore = defineStore('chat', () => {
  // 状态
  const sessions = ref<Session[]>([])
  const currentSessionId = ref<string | null>(null)
  const messages = ref<ChatMessageItem[]>([])
  const loading = ref(false)
  const sending = ref(false)
  const currentSources = ref<ChatSource[]>([])

  // 计算属性
  const currentSession = computed(() =>
    sessions.value.find(s => s.id === currentSessionId.value)
  )

  const hasMessages = computed(() => messages.value.length > 0)

  // 获取会话列表
  async function fetchSessions() {
    try {
      const response = await getSessionList()
      sessions.value = response.sessions
    } catch (error) {
      console.error('获取会话列表失败:', error)
    }
  }

  // 创建新会话
  async function newSession() {
    try {
      const session = await createSession()
      sessions.value.unshift(session)
      selectSession(session.id)
      return session
    } catch (error) {
      console.error('创建会话失败:', error)
      return null
    }
  }

  // 选择会话
  async function selectSession(sessionId: string) {
    if (currentSessionId.value === sessionId) return

    currentSessionId.value = sessionId
    loading.value = true

    try {
      const response = await getSessionMessages(sessionId)
      messages.value = response.messages.map((msg, index) => ({
        ...msg,
        id: `msg-${index}`,
        sources: msg.sources || []
      }))
    } catch (error) {
      console.error('获取消息失败:', error)
      messages.value = []
    } finally {
      loading.value = false
    }
  }

  // 发送消息（流式）
  function sendMessageStream(query: string, onComplete?: () => void) {
    return new Promise<void>((resolve, reject) => {
      sending.value = true

      // 保存发送消息时的会话ID，确保消息添加到正确的会话
      const activeSessionId = currentSessionId.value

      // 添加用户消息
      const userMsgId = `msg-${Date.now()}`
      messages.value.push({
        id: userMsgId,
        role: 'user',
        content: query,
        sources: []
      })

      // 添加AI消息占位
      const aiMsgId = `msg-${Date.now()}-ai`
      const aiMessage: ChatMessageItem = {
        id: aiMsgId,
        role: 'assistant',
        content: '',
        sources: [],
        loading: true
      }
      messages.value.push(aiMessage)

      let cancelFn: (() => void) | null = null

      cancelFn = createStreamChat(
        {
          query,
          session_id: activeSessionId || undefined
        },
        // onMessage
        (content, type) => {
          // 只更新当前活跃会话的消息
          if (currentSessionId.value === activeSessionId) {
            const aiMsg = messages.value.find(m => m.id === aiMsgId)
            if (aiMsg) {
              aiMsg.content += content
            }
          }
        },
        // onSources
        (sources, sessionId) => {
          // 只更新当前活跃会话的消息
          if (currentSessionId.value === activeSessionId) {
            currentSources.value = sources
            const aiMsg = messages.value.find(m => m.id === aiMsgId)
            if (aiMsg) {
              aiMsg.sources = sources
            }
          }
        },
        // onError
        (error) => {
          // 只更新当前活跃会话的消息
          if (currentSessionId.value === activeSessionId) {
            const aiMsg = messages.value.find(m => m.id === aiMsgId)
            if (aiMsg) {
              aiMsg.error = error
              aiMsg.loading = false
            }
          }
        },
        // onDone
        () => {
          sending.value = false
          // 只更新当前活跃会话的消息
          if (currentSessionId.value === activeSessionId) {
            const aiMsg = messages.value.find(m => m.id === aiMsgId)
            if (aiMsg) {
              aiMsg.loading = false
            }
          }
          onComplete?.()
          resolve()
        }
      )

      // 返回取消函数
      return cancelFn
    })
  }

  // 删除会话
  async function removeSession(sessionId: string) {
    try {
      await deleteSession(sessionId)
      sessions.value = sessions.value.filter(s => s.id !== sessionId)

      if (currentSessionId.value === sessionId) {
        currentSessionId.value = null
        messages.value = []
        // 选择第一个会话
        if (sessions.value.length > 0) {
          await selectSession(sessions.value[0].id)
        }
      }
    } catch (error) {
      console.error('删除会话失败:', error)
    }
  }

  // 清空当前会话消息
  function clearMessages() {
    messages.value = []
  }

  // 初始化
  async function init() {
    await fetchSessions()
    if (sessions.value.length > 0) {
      await selectSession(sessions.value[0].id)
    } else {
      await newSession()
    }
  }

  return {
    sessions,
    currentSessionId,
    messages,
    loading,
    sending,
    currentSources,
    currentSession,
    hasMessages,
    fetchSessions,
    newSession,
    selectSession,
    sendMessageStream,
    removeSession,
    clearMessages,
    init
  }
})
