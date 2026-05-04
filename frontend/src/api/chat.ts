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
 */
export function createStreamChat(
  request: ChatRequest,
  onMessage: (content: string, type: string) => void,
  onSources: (sources: ChatSource[], sessionId: string) => void,
  onError: (error: string) => void,
  onDone: () => void
): () => void {
  let connectCount = 0
  const maxAttempts = 3

  const connect = () => {
    const eventSource = new EventSource(
      `/api/chat/ask/stream?query=${encodeURIComponent(request.query)}&session_id=${request.session_id || ''}&top_k=${request.top_k || 5}`
    )

    eventSource.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)

        switch (data.type) {
          case 'content':
          case 'answer':
            onMessage(data.content, 'content')
            break
          case 'sources':
            onSources(data.sources || [], data.session_id)
            break
          case 'error':
            onError(data.content)
            break
          case 'done':
          case 'close':
            eventSource.close()
            onDone()
            break
        }
      } catch (e) {
        console.error('Parse SSE error:', e)
      }
    }

    eventSource.onerror = () => {
      eventSource.close()

      // 自动重连
      if (connectCount < maxAttempts) {
        connectCount++
        console.log(`SSE reconnecting... (${connectCount}/${maxAttempts})`)
        setTimeout(connect, 1000)
      } else {
        onError('连接失败，请检查网络')
        onDone()
      }
    }

    return eventSource
  }

  // 使用fetch进行流式请求（更可靠）
  const controller = new AbortController()
  let finished = false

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
        onError(e.message || '请求失败')
        onDone()
      }
    }
  }

  fetchStream()

  // 返回取消函数
  return () => {
    controller.abort()
  }
}
