<template>
  <div class="room-detail">
    <!-- 顶部信息栏 -->
    <el-card shadow="never" class="room-header-card">
      <div class="room-header">
        <div class="room-info">
          <h2>{{ roomStore.currentRoom?.title }}</h2>
          <div class="room-meta">
            <el-tag :type="roomStore.currentRoom?.status === 'active' ? 'success' : 'info'" size="small">
              {{ roomStore.currentRoom?.status === 'active' ? '进行中' : '已关闭' }}
            </el-tag>
            <span class="meta-item">
              <el-icon><Key /></el-icon>
              教室代码：{{ roomStore.currentRoom?.room_code }}
            </span>
            <span class="meta-item">
              <el-icon><User /></el-icon>
              在线人数：{{ roomStore.onlineCount }}
            </span>
            <span v-if="roomStore.currentRoom?.subject" class="meta-item">
              <el-icon><Collection /></el-icon>
              科目：{{ roomStore.currentRoom.subject }}
            </span>
          </div>
        </div>

        <div class="room-actions">
          <el-button @click="showQrDialog = true">
            <el-icon><QrCodeIcon /></el-icon>
            二维码
          </el-button>
          <el-button
            v-if="roomStore.currentRoom?.status === 'active'"
            type="danger"
            @click="handleCloseRoom"
          >
            关闭教室
          </el-button>
        </div>
      </div>
    </el-card>

    <!-- WebSocket 连接状态 -->
    <div v-if="!isConnected" class="ws-status">
      <el-alert type="warning" :closable="false" show-icon>
        <template #title>
          正在连接实时通信服务...
        </template>
      </el-alert>
    </div>

    <!-- 主体内容 -->
    <el-row :gutter="16" class="room-body">
      <!-- 左侧：课件预览 / 幻灯片展示 -->
      <el-col :span="14">
        <el-card shadow="never" class="slide-panel">
          <template #header>
            <div class="panel-header">
              <span>课件展示</span>
              <el-button
                v-if="currentPresentation"
                text
                type="primary"
                size="small"
                @click="enterPresentationMode"
              >
                全屏演示
              </el-button>
            </div>
          </template>

          <div v-if="currentPresentation" class="slide-area">
            <div class="slide-placeholder">
              <el-icon :size="64" color="#c0c4cc"><Document /></el-icon>
              <p>{{ currentPresentation.title }}</p>
              <p class="slide-hint">点击"全屏演示"开始放映课件</p>
            </div>
          </div>

          <el-empty v-else description="暂未加载课件，请在课件库中选择" />
        </el-card>
      </el-col>

      <!-- 右侧：互动面板 -->
      <el-col :span="10">
        <!-- 学生问题列表 -->
        <el-card shadow="never" class="question-panel">
          <template #header>
            <div class="panel-header">
              <span>学生提问 ({{ questions.length }})</span>
              <el-select v-model="questionFilter" size="small" style="width: 100px;">
                <el-option label="全部" value="" />
                <el-option label="待审核" value="pending" />
                <el-option label="已通过" value="approved" />
                <el-option label="已展示" value="displayed" />
              </el-select>
            </div>
          </template>

          <div v-loading="questionsLoading" class="question-list">
            <el-empty v-if="filteredQuestions.length === 0" description="暂无提问" />

            <QuestionItem
              v-for="q in filteredQuestions"
              :key="q.id"
              :question="q"
              @approve="handleApproveQuestion"
              @reject="handleRejectQuestion"
              @display="handleDisplayQuestion"
            />
          </div>
        </el-card>

        <!-- 投票面板 -->
        <el-card shadow="never" class="vote-panel-card">
          <template #header>
            <div class="panel-header">
              <span>课堂投票</span>
              <el-button text type="primary" size="small" @click="showVoteDialog = true">
                发起投票
              </el-button>
            </div>
          </template>

          <VotePanel
            v-if="currentVote"
            :vote="currentVote"
            :results="voteResults"
          />
          <el-empty v-else description="暂无进行中的投票" />
        </el-card>
      </el-col>
    </el-row>

    <!-- 二维码弹窗 -->
    <el-dialog v-model="showQrDialog" title="学生扫码加入" width="360px" align-center>
      <div class="qr-dialog-content">
        <p class="qr-room-code">教室代码：{{ roomStore.currentRoom?.room_code }}</p>
        <QrCode :value="joinUrl" :size="200" />
        <p class="qr-hint">请使用 QX课堂 学生端扫描二维码加入教室</p>
      </div>
    </el-dialog>

    <!-- 发起投票弹窗 -->
    <el-dialog v-model="showVoteDialog" title="发起投票" width="480px">
      <el-form
        ref="voteFormRef"
        :model="voteForm"
        :rules="voteRules"
        label-width="80px"
      >
        <el-form-item label="投票标题" prop="title">
          <el-input v-model="voteForm.title" placeholder="请输入投票标题" />
        </el-form-item>

        <el-form-item label="投票选项">
          <div class="vote-options">
            <div v-for="(opt, idx) in voteForm.options" :key="idx" class="vote-option-item">
              <el-input v-model="voteForm.options[idx]" :placeholder="`选项 ${idx + 1}`" />
              <el-button
                text
                type="danger"
                :disabled="voteForm.options.length <= 2"
                @click="removeVoteOption(idx)"
              >
                <el-icon><Delete /></el-icon>
              </el-button>
            </div>
            <el-button text type="primary" @click="addVoteOption">
              <el-icon><Plus /></el-icon>
              添加选项
            </el-button>
          </div>
        </el-form-item>

        <el-form-item label="多选">
          <el-switch v-model="voteForm.is_multi" active-text="允许多选" />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="showVoteDialog = false">取消</el-button>
        <el-button type="primary" :loading="voteSubmitting" @click="handleSubmitVote">
          发起投票
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox, type FormInstance, type FormRules } from 'element-plus'
import {
  Key, User, Collection, Document, Delete, Plus,
} from '@element-plus/icons-vue'
import { useRoomStore } from '@/stores/modules/room'
import { usePresentationStore } from '@/stores/modules/presentation'
import { useWebSocket } from '@/composables/useWebSocket'
import {
  getQuestions,
  approveQuestion,
  rejectQuestion,
  displayQuestion,
  submitVote,
  getVoteResults,
  type QuestionInfo,
  type VoteInfo,
  type VoteResult,
} from '@/api/modules/interaction'
import QuestionItem from '@/components/business/QuestionItem.vue'
import VotePanel from '@/components/business/VotePanel.vue'
import QrCode from '@/components/business/QrCode.vue'

const QrCodeIcon = Key // 复用图标

const route = useRoute()
const router = useRouter()
const roomStore = useRoomStore()
const presentationStore = usePresentationStore()

const roomId = computed(() => Number(route.params.id))
const currentPresentation = computed(() => presentationStore.currentPresentation)

// ==================== WebSocket ====================
const { isConnected, send, on, off } = useWebSocket(roomId)

// ==================== 问题列表 ====================
const questions = ref<QuestionInfo[]>([])
const questionsLoading = ref(false)
const questionFilter = ref('')

const filteredQuestions = computed(() => {
  if (!questionFilter.value) return questions.value
  return questions.value.filter((q) => q.status === questionFilter.value)
})

async function fetchQuestions() {
  questionsLoading.value = true
  try {
    questions.value = await getQuestions(roomId.value)
  } finally {
    questionsLoading.value = false
  }
}

async function handleApproveQuestion(question: QuestionInfo) {
  await approveQuestion(roomId.value, question.id)
  question.status = 'approved'
  ElMessage.success('已通过')
}

async function handleRejectQuestion(question: QuestionInfo) {
  await rejectQuestion(roomId.value, question.id)
  question.status = 'rejected'
  ElMessage.success('已拒绝')
}

async function handleDisplayQuestion(question: QuestionInfo) {
  await displayQuestion(roomId.value, question.id)
  question.status = 'displayed'
  // 通过 WebSocket 通知所有学生
  send('question_displayed', { question_id: question.id })
  ElMessage.success('已展示给学生')
}

// ==================== 投票 ====================
const showVoteDialog = ref(false)
const voteSubmitting = ref(false)
const voteFormRef = ref<FormInstance>()
const currentVote = ref<VoteInfo | null>(null)
const voteResults = ref<VoteResult | null>(null)

const voteForm = reactive({
  title: '',
  options: ['', ''],
  is_multi: false,
})

const voteRules: FormRules = {
  title: [{ required: true, message: '请输入投票标题', trigger: 'blur' }],
}

function addVoteOption() {
  if (voteForm.options.length >= 8) {
    ElMessage.warning('最多 8 个选项')
    return
  }
  voteForm.options.push('')
}

function removeVoteOption(idx: number) {
  voteForm.options.splice(idx, 1)
}

async function handleSubmitVote() {
  const valid = await voteFormRef.value?.validate().catch(() => false)
  if (!valid) return

  const validOptions = voteForm.options.filter((o) => o.trim())
  if (validOptions.length < 2) {
    ElMessage.warning('至少需要 2 个有效选项')
    return
  }

  voteSubmitting.value = true
  try {
    const vote = await submitVote(roomId.value, {
      title: voteForm.title,
      options: validOptions,
      is_multi: voteForm.is_multi,
    })
    currentVote.value = vote
    showVoteDialog.value = false
    ElMessage.success('投票已发起')
    // 通过 WebSocket 通知学生
    send('vote_started', { vote_id: vote.id })
  } finally {
    voteSubmitting.value = false
  }
}

// ==================== 教室操作 ====================
const showQrDialog = ref(false)

const joinUrl = computed(() => {
  if (!roomStore.currentRoom) return ''
  return `${window.location.origin}/join?code=${roomStore.currentRoom.room_code}`
})

async function handleCloseRoom() {
  try {
    await ElMessageBox.confirm('确定要关闭教室吗？关闭后学生将无法继续互动。', '关闭教室', {
      type: 'warning',
      confirmButtonText: '确定关闭',
      cancelButtonText: '取消',
    })
    await roomStore.closeRoom(roomId.value)
    ElMessage.success('教室已关闭')
  } catch {
    // 用户取消
  }
}

function enterPresentationMode() {
  if (currentPresentation.value) {
    router.push(`/presentations/${currentPresentation.value.id}/present`)
  }
}

// ==================== WebSocket 事件 ====================
const onNewQuestion = (payload: any) => {
  questions.value.unshift(payload as QuestionInfo)
}

const onOnlineCountChange = (payload: any) => {
  roomStore.setOnlineCount(payload.count)
}

// ==================== 生命周期 ====================
onMounted(async () => {
  await roomStore.setCurrentRoom(roomId.value)
  fetchQuestions()

  // 注册 WebSocket 事件
  on('new_question', onNewQuestion)
  on('online_count', onOnlineCountChange)
})

onUnmounted(() => {
  off('new_question', onNewQuestion)
  off('online_count', onOnlineCountChange)
})
</script>

<style scoped>
.room-detail {
  padding: 24px;
}

.room-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}

.room-info h2 {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 8px;
}

.room-meta {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  color: #606266;
}

.room-actions {
  display: flex;
  gap: 8px;
}

.ws-status {
  margin-bottom: 16px;
}

.room-body {
  margin-top: 16px;
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 600;
}

.slide-panel {
  min-height: 400px;
}

.slide-area {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 350px;
}

.slide-placeholder {
  text-align: center;
  color: #909399;
}

.slide-placeholder p {
  margin: 12px 0 0;
  font-size: 16px;
}

.slide-hint {
  font-size: 13px !important;
  color: #c0c4cc !important;
}

.question-panel {
  margin-bottom: 16px;
}

.question-list {
  max-height: 400px;
  overflow-y: auto;
}

.vote-options {
  width: 100%;
}

.vote-option-item {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.vote-option-item .el-input {
  flex: 1;
}

.qr-dialog-content {
  text-align: center;
}

.qr-room-code {
  font-size: 18px;
  font-weight: 600;
  color: #409eff;
  margin-bottom: 16px;
}

.qr-hint {
  font-size: 13px;
  color: #909399;
  margin-top: 12px;
}
</style>
