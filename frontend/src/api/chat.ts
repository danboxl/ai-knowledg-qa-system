/**
 * 聊天相关 API
 */
import api from './axios'

export interface ChatSource {
  document_id: string
  document_name: string
  content: string
  score: number
}

export interface ChatMessage {
  role: 'user' | 'assistant' | 'system'
  content: string
  sources?: ChatSource[]
  created_at?: string
}

export interface ChatRequest {
  query: string
  session_id?: string
  top_k?: number
}

export interface ChatResponse {
  answer: string
  sources: ChatSource[]
  session_id: string
}

/**
 * 发送问题（非流式）
 */
export async function sendQuestion(request: ChatRequest): Promise<ChatResponse> {
  return api.post('/chat/ask', request)
}

/**
 * 发送问题（流式）
 * 使用 fetch 实现，支持 POST 请求和自动重试
 */
export function createStreamChat(
  request: ChatRequest,
  onMessage: (content: string, type: string) => void,
  onSources: (sources: ChatSource[], sessionId: string) => void,
  onError: (error: string) => void,
  onDone: () => void
): () => void {
  const controller = new AbortController()
  let finished = false
  let retryCount = 0
  const maxRetries = 2

  const fetchStream = async () => {
    try {
      const response = await fetch('/api/chat/ask/stream', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(request),
        signal: controller.signal
      })

      if (!response.ok) {
        throw new Error(`HTTP error: ${response.status}`)
      }

      const reader = response.body?.getReader()
      if (!reader) {
        throw new Error('无法读取响应流')
      }

      const decoder = new TextDecoder()
      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() || ''

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const data = JSON.parse(line.slice(6))
              switch (data.type) {
                case 'content':
                  onMessage(data.content, 'content')
                  break
                case 'answer':
                  onMessage(data.content, 'answer')
                  break
                case 'sources':
                  onSources(data.sources || [], data.session_id)
                  break
                case 'error':
                  onError(data.content)
                  break
                case 'done':
                case 'close':
                  finished = true
                  onDone()
                  break
              }
            } catch (e) {
              // 忽略解析错误
            }
          }
        }
      }

      if (!finished) {
        onDone()
      }
    } catch (e: any) {
      if (e.name !== 'AbortError') {
        // 自动重试
        if (retryCount < maxRetries) {
          retryCount++
          console.log(`请求失败，${1000 * retryCount}ms 后重试... (${retryCount}/${maxRetries})`)
          await new Promise(resolve => setTimeout(resolve, 1000 * retryCount))
          await fetchStream()
        } else {
          onError(e.message || '请求失败')
          onDone()
        }
      }
    }
  }

  fetchStream()

  // 返回取消函数
  return () => {
    controller.abort()
  }
}
