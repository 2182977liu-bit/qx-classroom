<template>
  <el-card shadow="hover" class="room-card" @click="$emit('click')">
    <div class="card-body">
      <div class="card-header">
        <h3 class="card-title">{{ room.title }}</h3>
        <el-tag :type="statusType" size="small">{{ statusText }}</el-tag>
      </div>

      <div class="card-meta">
        <span v-if="room.subject" class="meta-item">
          <el-icon><Collection /></el-icon>
          {{ room.subject }}
        </span>
        <span class="meta-item">
          <el-icon><Key /></el-icon>
          {{ room.room_code }}
        </span>
        <span class="meta-item">
          <el-icon><User /></el-icon>
          {{ room.online_count }} 人在线
        </span>
      </div>

      <div class="card-footer">
        <span class="create-time">{{ formatDate(room.created_at) }}</span>
        <span class="max-students">上限 {{ room.max_students }} 人</span>
      </div>
    </div>
  </el-card>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { Collection, Key, User } from '@element-plus/icons-vue'
import type { RoomInfo } from '@/api/modules/room'

const props = defineProps<{
  room: RoomInfo
}>()

defineEmits<{
  (e: 'click'): void
}>()

const statusType = computed(() => {
  return props.room.status === 'active' ? 'success' : 'info'
})

const statusText = computed(() => {
  return props.room.status === 'active' ? '进行中' : '已关闭'
})

function formatDate(dateStr: string) {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  return d.toLocaleDateString('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  })
}
</script>

<style scoped>
.room-card {
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
  margin-bottom: 16px;
}

.room-card:hover {
  transform: translateY(-2px);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
  margin-right: 8px;
}

.card-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 12px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  color: #909399;
}

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
  color: #c0c4cc;
}

.create-time {
  color: #c0c4cc;
}

.max-students {
  color: #c0c4cc;
}
</style>
