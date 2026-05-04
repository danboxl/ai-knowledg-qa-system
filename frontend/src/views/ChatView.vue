<template>
  <div class="chat-container">
    <!-- 侧边栏 -->
    <aside class="sidebar">
      <div class="sidebar-header">
        <h2>知识库问答</h2>
        <el-button type="primary" @click="handleNewChat" :icon="Plus">新建会话</el-button>
      </div>

      <div class="session-list">
        <div
          v-for="session in chatStore.sessions"
          :key="session.id"
          class="session-item"
          :class="{ active: session.id === chatStore.currentSessionId }"
          @click="chatStore.selectSession(session.id)"
        >
          <el-icon><ChatDotRound /></el-icon>
          <span class="session-title">{{ session.title }}</span>
          <el-dropdown trigger="click" @command="(cmd: string) => handleSessionCommand(cmd, session.id)">
            <el-icon class="session-action" @click.stop><MoreFilled /></el-icon>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="delete">删除会话</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>

      <div class="sidebar-footer">
        <el-button @click="router.push('/documents')">
          <el-icon><Document /></el-icon>
          文档管理
        </el-button>
      </div>
    </aside>

    <!-- 主聊天区域 -->
    <main class="chat-main">
      <!-- 消息列表 -->
      <div class="message-list" ref="messageListRef">
        <div v-if="!chatStore.hasMessages" class="empty-state">
          <el-icon size="64"><ChatLineRound /></el-icon>
          <h3>开始对话</h3>
          <p>输入问题，我会从知识库中寻找答案</p>
          <div class="quick-questions">
            <el-tag
              v-for="q in quickQuestions"
              :key="q"
              class="quick-tag"
              @click="handleQuickQuestion(q)"
            >
              {{ q }}
            </el-tag>
          </div>
        </div>

        <div
          v-for="msg in chatStore.messages"
          :key="msg.id"
          class="message"
          :class="msg.role"
        >
          <div class="message-avatar">
            <el-avatar :size="36" :icon="msg.role === 'user' ? UserIcon : BotIcon" />
          </div>
          <div class="message-content">
            <div class="message-header" v-if="msg.role === 'assistant'">
              <span class="message-time">{{ formatTime(msg.created_at) }}</span>
              <div class="message-actions">
                <el-tooltip content="复制" placement="top">
                  <el-button text size="small" @click="copyMessage(msg.content)" class="action-btn">
                    <el-icon><CopyDocument /></el-icon>
                  </el-button>
                </el-tooltip>
              </div>
            </div>
            <div class="message-text markdown-body" v-html="renderMarkdown(msg.content)"></div>
            <div v-if="msg.loading" class="message-loading">
              <span class="loading-text">正在思考</span>
              <span class="loading-dots">
                <span class="dot"></span>
                <span class="dot"></span>
                <span class="dot"></span>
              </span>
              <span class="typing-cursor"></span>
            </div>

            <div v-if="msg.error" class="message-error">
              <el-alert type="error" :closable="false">{{ msg.error }}</el-alert>
            </div>

            <div v-if="msg.sources && msg.sources.length > 0" class="message-sources">
              <div class="sources-header">
                <el-icon><Tickets /></el-icon>
                <span>参考来源 ({{ msg.sources.length }})</span>
              </div>
              <div
                class="source-item"
                v-for="(source, idx) in msg.sources"
                :key="idx"
                @click="handleSourceClick(source)"
              >
                <div class="source-info">
                  <el-icon class="source-icon"><Document /></el-icon>
                  <span class="source-name">{{ source.document_name }}</span>
                </div>
                <div class="source-meta">
                  <span class="source-score">{{ (source.score * 100).toFixed(0) }}%</span>
                  <el-icon class="source-arrow"><ArrowRight /></el-icon>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 输入区域 -->
      <div class="input-area">
        <el-input
          v-model="inputText"
          type="textarea"
          :rows="2"
          placeholder="输入问题，按Enter发送..."
          resize="none"
          @keydown.enter.exact.prevent="handleSend"
          :disabled="chatStore.sending"
        />
        <el-button
          type="primary"
          :loading="chatStore.sending"
          @click="handleSend"
          :disabled="!inputText.trim()"
        >
          <el-icon v-if="!chatStore.sending"><Promotion /></el-icon>
          发送
        </el-button>
      </div>
    </main>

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
            <el-descriptions-item label="块数">{{ previewDocument.chunk_count }}</el-descriptions-item>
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
import { ref, nextTick, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { marked } from 'marked'
import { useChatStore } from '@/stores/chat'
import { useDocumentStore } from '@/stores/documents'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Plus,
  ChatDotRound,
  ChatLineRound,
  Document,
  MoreFilled,
  User,
  Promotion,
  Loading,
  Tickets,
  CopyDocument,
  ArrowRight
} from '@element-plus/icons-vue'
import type { ChatSource } from '@/api/chat'

const router = useRouter()
const chatStore = useChatStore()
const documentStore = useDocumentStore()

// 暴露 router 到模板
defineExpose({ router })

const inputText = ref('')
const messageListRef = ref<HTMLElement | null>(null)
const previewDrawerVisible = ref(false)
const previewLoading = ref(false)
const previewChunks = ref<Array<{chunk_index: number; content: string}>>([])
const previewDocumentId = ref<string | null>(null)

const quickQuestions = [
  '这个系统能做什么？',
  '如何上传文档？',
  '支持哪些文件格式？'
]

const UserIcon = User
const BotIcon = ChatDotRound

// 预览的文档
const previewDocument = computed(() => {
  if (!previewDocumentId.value) return null
  return documentStore.documents.find(doc => doc.id === previewDocumentId.value)
})

// 格式化时间
function formatTime(timeStr?: string): string {
  if (!timeStr) return ''
  const date = new Date(timeStr)
  return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}

// 渲染Markdown
function renderMarkdown(text: string): string {
  if (!text) return ''
  return marked.parse(text) as string
}

// 复制消息
async function copyMessage(content: string) {
  try {
    await navigator.clipboard.writeText(content)
    ElMessage.success('已复制到剪贴板')
  } catch (error) {
    ElMessage.error('复制失败')
  }
}

// 来源点击
async function handleSourceClick(source: ChatSource) {
  previewDocumentId.value = source.document_id
  previewDrawerVisible.value = true
}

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

// 发送消息
async function handleSend() {
  const text = inputText.value.trim()
  if (!text || chatStore.sending) return

  inputText.value = ''

  await chatStore.sendMessageStream(text)
  scrollToBottom()
}

// 新建会话
async function handleNewChat() {
  await chatStore.newSession()
  scrollToBottom()
}

// 快捷问题
function handleQuickQuestion(question: string) {
  inputText.value = question
  handleSend()
}

// 会话操作
async function handleSessionCommand(command: string, sessionId: string) {
  if (command === 'delete') {
    try {
      await ElMessageBox.confirm('确定要删除这个会话吗？', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      })
      await chatStore.removeSession(sessionId)
    } catch {
      // 取消删除
    }
  }
}

// 滚动到底部
function scrollToBottom() {
  nextTick(() => {
    if (messageListRef.value) {
      messageListRef.value.scrollTop = messageListRef.value.scrollHeight
    }
  })
}

onMounted(async () => {
  await chatStore.init()
  await documentStore.init()
  scrollToBottom()
})
</script>

<style scoped>
.chat-container {
  display: flex;
  height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e8f0 100%);
}

/* 侧边栏 */
.sidebar {
  width: 280px;
  background: #fff;
  border-right: 1px solid #e4e7ed;
  display: flex;
  flex-direction: column;
  box-shadow: 2px 0 8px rgba(0, 0, 0, 0.05);
}

.sidebar-header {
  padding: 20px;
  border-bottom: 1px solid #e4e7ed;
}

.sidebar-header h2 {
  margin: 0 0 16px 0;
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}

.session-list {
  flex: 1;
  overflow-y: auto;
  padding: 12px;
}

.session-item {
  display: flex;
  align-items: center;
  padding: 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  margin-bottom: 4px;
}

.session-item:hover {
  background: #f5f7fa;
}

.session-item.active {
  background: linear-gradient(135deg, #ecf5ff 0%, #e6f0ff 100%);
  color: #409eff;
}

.session-item .el-icon {
  margin-right: 10px;
  flex-shrink: 0;
}

.session-title {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 14px;
}

.session-action {
  opacity: 0;
  transition: opacity 0.2s;
}

.session-item:hover .session-action {
  opacity: 1;
}

.sidebar-footer {
  padding: 16px;
  border-top: 1px solid #e4e7ed;
}

.sidebar-footer .el-button {
  width: 100%;
}

/* 主聊天区域 */
.chat-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.message-list {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #909399;
  text-align: center;
}

.empty-state h3 {
  margin: 20px 0 10px;
  font-size: 20px;
  color: #303133;
}

.empty-state p {
  margin-bottom: 20px;
}

.quick-questions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  justify-content: center;
}

.quick-tag {
  cursor: pointer;
  transition: all 0.2s;
}

.quick-tag:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.3);
}

/* 消息样式 */
.message {
  display: flex;
  margin-bottom: 24px;
  animation: messageSlideIn 0.3s ease;
}

@keyframes messageSlideIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.message.user {
  flex-direction: row-reverse;
}

.message-avatar {
  flex-shrink: 0;
  margin: 0 12px;
}

.message-avatar :deep(.el-avatar) {
  background: linear-gradient(135deg, #409eff 0%, #66b1ff 100%);
}

.message.user .message-avatar :deep(.el-avatar) {
  background: linear-gradient(135deg, #67c23a 0%, #85ce61 100%);
}

.message-content {
  max-width: 70%;
}

.message.user .message-content {
  text-align: right;
}

.message-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 6px;
}

.message-time {
  font-size: 12px;
  color: #909399;
}

.message-actions {
  opacity: 0;
  transition: opacity 0.2s;
}

.message:hover .message-actions {
  opacity: 1;
}

.action-btn {
  padding: 4px;
  color: #909399;
  transition: color 0.2s;
}

.action-btn:hover {
  color: #409eff;
}

.message-text {
  padding: 14px 18px;
  border-radius: 16px;
  background: #fff;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  line-height: 1.7;
  transition: box-shadow 0.2s;
}

.message-text:hover {
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12);
}

.message.user .message-text {
  background: linear-gradient(135deg, #409eff 0%, #66b1ff 100%);
  color: #fff;
  box-shadow: 0 2px 12px rgba(64, 158, 255, 0.3);
}

/* 加载动画 */
.message-loading {
  display: flex;
  align-items: center;
  gap: 4px;
  margin-top: 8px;
  color: #909399;
  font-size: 13px;
}

.loading-text {
  margin-right: 4px;
}

.loading-dots {
  display: flex;
  gap: 3px;
}

.dot {
  width: 4px;
  height: 4px;
  background: #909399;
  border-radius: 50%;
  animation: bounce 1.4s infinite ease-in-out both;
}

.dot:nth-child(1) {
  animation-delay: -0.32s;
}

.dot:nth-child(2) {
  animation-delay: -0.16s;
}

@keyframes bounce {
  0%, 80%, 100% {
    transform: scale(0);
  }
  40% {
    transform: scale(1);
  }
}

.typing-cursor {
  display: inline-block;
  width: 2px;
  height: 14px;
  background: #409eff;
  margin-left: 4px;
  animation: blink 1s infinite;
  vertical-align: middle;
}

@keyframes blink {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0;
  }
}

.message-error {
  margin-top: 8px;
}

/* 来源列表 */
.message-sources {
  margin-top: 14px;
  padding: 14px;
  background: linear-gradient(135deg, #f5f7fa 0%, #f0f2f5 100%);
  border-radius: 12px;
  font-size: 13px;
  border: 1px solid #e4e7ed;
}

.sources-header {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 10px;
  color: #606266;
  font-weight: 500;
}

.source-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 12px;
  background: #fff;
  border-radius: 8px;
  margin-bottom: 6px;
  cursor: pointer;
  transition: all 0.2s;
  border: 1px solid transparent;
}

.source-item:last-child {
  margin-bottom: 0;
}

.source-item:hover {
  border-color: #409eff;
  box-shadow: 0 2px 8px rgba(64, 158, 255, 0.15);
  transform: translateX(4px);
}

.source-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.source-icon {
  color: #909399;
  font-size: 14px;
}

.source-name {
  color: #409eff;
  font-weight: 500;
}

.source-meta {
  display: flex;
  align-items: center;
  gap: 6px;
}

.source-score {
  color: #67c23a;
  font-weight: 500;
  font-size: 12px;
  background: rgba(103, 194, 58, 0.1);
  padding: 2px 8px;
  border-radius: 10px;
}

.source-arrow {
  color: #c0c4cc;
  font-size: 12px;
  transition: all 0.2s;
}

.source-item:hover .source-arrow {
  color: #409eff;
  transform: translateX(2px);
}

/* 输入区域 */
.input-area {
  padding: 16px 20px;
  background: #fff;
  border-top: 1px solid #e4e7ed;
  display: flex;
  gap: 12px;
  align-items: flex-end;
  box-shadow: 0 -2px 10px rgba(0, 0, 0, 0.03);
}

.input-area .el-textarea {
  flex: 1;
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
