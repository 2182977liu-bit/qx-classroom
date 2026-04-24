<template>
  <div class="question-item" :class="[`status-${question.status}`]">
    <div class="question-header">
      <el-avatar :size="28" class="student-avatar">
        {{ question.student_name?.charAt(0) || '?' }}
      </el-avatar>
      <div class="question-meta">
        <span class="student-name">{{ question.student_name }}</span>
        <span class="question-time">{{ formatDate(question.created_at) }}</span>
      </div>
      <el-tag :type="statusType" size="small">{{ statusText }}</el-tag>
    </div>

    <div class="question-content">
      {{ question.content }}
    </div>

    <!-- 操作按钮（仅待审核状态显示） -->
    <div v-if="question.status === 'pending'" class="question-actions">
      <el-button size="small" type="success" @click="$emit('approve', question)">
        <el-icon><Select /></el-icon>
        通过
      </el-button>
      <el-button size="small" type="danger" @click="$emit('reject', question)">
        <el-icon><CloseBold /></el-icon>
        拒绝
      </el-button>
      <el-button size="small" type="primary" @click="$emit('display', question)">
        <el-icon><View /></el-icon>
        展示
      </el-button>
    </div>

    <!-- 已展示状态 -->
    <div v-if="question.status === 'displayed'" class="question-actions">
      <el-tag type="warning" size="small" effect="plain">
        <el-icon><VideoPlay /></el-icon>
        正在展示中
      </el-tag>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { Select, CloseBold, View, VideoPlay } from '@element-plus/icons-vue'
import type { QuestionInfo } from '@/api/modules/interaction'

const props = defineProps<{
  question: QuestionInfo
}>()

defineEmits<{
  (e: 'approve', question: QuestionInfo): void
  (e: 'reject', question: QuestionInfo): void
  (e: 'display', question: QuestionInfo): void
}>()

const statusType = computed(() => {
  const map: Record<string, string> = {
    pending: 'warning',
    approved: 'success',
    rejected: 'danger',
    displayed: '',
  }
  return (map[props.question.status] || 'info') as any
})

const statusText = computed(() => {
  const map: Record<string, string> = {
    pending: '待审核',
    approved: '已通过',
    rejected: '已拒绝',
    displayed: '已展示',
  }
  return map[props.question.status] || props.question.status
})

function formatDate(dateStr: string) {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  return d.toLocaleTimeString('zh-CN', {
    hour: '2-digit',
    minute: '2-digit',
  })
}
</script>

<style scoped>
.question-item {
  padding: 12px;
  border-radius: 8px;
  border: 1px solid #ebeef5;
  margin-bottom: 8px;
  transition: background-color 0.2s;
}

.question-item:hover {
  background-color: #f5f7fa;
}

.question-item.status-displayed {
  border-color: #e6a23c;
  background-color: #fdf6ec;
}

.question-item.status-rejected {
  opacity: 0.6;
}

.question-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.student-avatar {
  background: #409eff;
  color: #fff;
  font-size: 12px;
  flex-shrink: 0;
}

.question-meta {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.student-name {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
}

.question-time {
  font-size: 12px;
  color: #c0c4cc;
}

.question-content {
  font-size: 14px;
  color: #606266;
  line-height: 1.6;
  margin-bottom: 8px;
  word-break: break-word;
}

.question-actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
}
</style>
