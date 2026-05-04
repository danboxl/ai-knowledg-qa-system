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
        <el-button @click="$router.push('/documents')">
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
            <el-avatar :size="36" :icon="msg.role === 'user' ? 'User' : 'ChatDotRound'" />
          </div>
          <div class="message-content">
            <div class="message-text markdown-body" v-html="renderMarkdown(msg.content)"></div>

            <div v-if="msg.loading" class="message-loading">
              <el-icon class="is-loading"><Loading /></el-icon>
              正在思考...
            </div>

            <div v-if="msg.error" class="message-error">
              <el-alert type="error" :closable="false">{{ msg.error }}</el-alert>
            </div>

            <div v-if="msg.sources && msg.sources.length > 0" class="message-sources">
              <div class="sources-header">
                <el-icon><Tickets /></el-icon>
                参考来源 ({{ msg.sources.length }})
              </div>
              <div class="source-item" v-for="(source, idx) in msg.sources" :key="idx">
                <span class="source-name">{{ source.document_name }}</span>
                <span class="source-score">相关度: {{ (source.score * 100).toFixed(0) }}%</span>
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
  </div>
</template>

<script setup lang="ts">
import { ref, nextTick, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { marked } from 'marked'
import { useChatStore } from '@/stores/chat'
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
  Tickets
} from '@element-plus/icons-vue'

const router = useRouter()
const chatStore = useChatStore()

const inputText = ref('')
const messageListRef = ref<HTMLElement | null>(null)

const quickQuestions = [
  '这个系统能做什么？',
  '如何上传文档？',
  '支持哪些文件格式？'
]

// 渲染Markdown
function renderMarkdown(text: string): string {
  if (!text) return ''
  return marked.parse(text) as string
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
  scrollToBottom()
})
</script>

<style scoped>
.chat-container {
  display: flex;
  height: 100vh;
  background: #f5f7fa;
}

/* 侧边栏 */
.sidebar {
  width: 280px;
  background: #fff;
  border-right: 1px solid #e4e7ed;
  display: flex;
  flex-direction: column;
}

.sidebar-header {
  padding: 20px;
  border-bottom: 1px solid #e4e7ed;
}

.sidebar-header h2 {
  margin: 0 0 16px 0;
  font-size: 18px;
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
  transition: background 0.2s;
  margin-bottom: 4px;
}

.session-item:hover {
  background: #f5f7fa;
}

.session-item.active {
  background: #ecf5ff;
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
}

/* 消息样式 */
.message {
  display: flex;
  margin-bottom: 20px;
}

.message.user {
  flex-direction: row-reverse;
}

.message-avatar {
  flex-shrink: 0;
  margin: 0 12px;
}

.message-content {
  max-width: 70%;
}

.message.user .message-content {
  text-align: right;
}

.message-text {
  padding: 12px 16px;
  border-radius: 12px;
  background: #fff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  line-height: 1.6;
}

.message.user .message-text {
  background: #409eff;
  color: #fff;
}

.message-loading {
  margin-top: 8px;
  color: #909399;
  font-size: 13px;
}

.message-error {
  margin-top: 8px;
}

.message-sources {
  margin-top: 12px;
  padding: 12px;
  background: #f5f7fa;
  border-radius: 8px;
  font-size: 13px;
}

.sources-header {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 8px;
  color: #606266;
  font-weight: 500;
}

.source-item {
  display: flex;
  justify-content: space-between;
  padding: 6px 0;
  border-bottom: 1px solid #e4e7ed;
}

.source-item:last-child {
  border-bottom: none;
}

.source-name {
  color: #409eff;
}

.source-score {
  color: #909399;
}

/* 输入区域 */
.input-area {
  padding: 16px 20px;
  background: #fff;
  border-top: 1px solid #e4e7ed;
  display: flex;
  gap: 12px;
  align-items: flex-end;
}

.input-area .el-textarea {
  flex: 1;
}
</style>
