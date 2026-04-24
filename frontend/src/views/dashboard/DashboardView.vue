<template>
  <div class="dashboard">
    <!-- 欢迎区域 -->
    <div class="welcome-section">
      <h2>欢迎回来，{{ displayName }}</h2>
      <p class="welcome-desc">今天也是充满活力的一天，开始您的互动教学吧！</p>
    </div>

    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="8">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: #ecf5ff;">
              <el-icon :size="28" color="#409eff"><Monitor /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ roomStore.total }}</div>
              <div class="stat-label">教室总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: #f0f9eb;">
              <el-icon :size="28" color="#67c23a"><Document /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ presentationStore.total }}</div>
              <div class="stat-label">课件总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: #fdf6ec;">
              <el-icon :size="28" color="#e6a23c"><Connection /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ activeRoomCount }}</div>
              <div class="stat-label">进行中教室</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 快捷操作 -->
    <el-row :gutter="20" class="actions-row">
      <el-col :span="12">
        <el-card shadow="hover" class="action-card" @click="router.push('/rooms/create')">
          <div class="action-content">
            <el-icon :size="40" color="#409eff"><Plus /></el-icon>
            <div>
              <h3>创建教室</h3>
              <p>快速创建一个新的互动教室</p>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover" class="action-card" @click="router.push('/presentations')">
          <div class="action-content">
            <el-icon :size="40" color="#67c23a"><FolderOpened /></el-icon>
            <div>
              <h3>浏览课件</h3>
              <p>查看和管理您的课件库</p>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 最近教室 -->
    <el-card shadow="never" class="recent-section">
      <template #header>
        <div class="section-header">
          <span>最近教室</span>
          <el-button text type="primary" @click="router.push('/rooms')">
            查看全部
          </el-button>
        </div>
      </template>

      <el-empty v-if="roomStore.rooms.length === 0" description="暂无教室，快去创建一个吧！" />

      <el-table v-else :data="recentRooms" stripe>
        <el-table-column prop="title" label="教室名称" min-width="200" />
        <el-table-column prop="room_code" label="教室代码" width="120" />
        <el-table-column prop="subject" label="科目" width="120">
          <template #default="{ row }">
            {{ row.subject || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'active' ? 'success' : 'info'" size="small">
              {{ row.status === 'active' ? '进行中' : '已关闭' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-button
              text
              type="primary"
              size="small"
              @click="router.push(`/rooms/${row.id}`)"
            >
              进入
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Monitor, Document, Connection, Plus, FolderOpened } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/modules/user'
import { useRoomStore } from '@/stores/modules/room'
import { usePresentationStore } from '@/stores/modules/presentation'

const router = useRouter()
const userStore = useUserStore()
const roomStore = useRoomStore()
const presentationStore = usePresentationStore()

const displayName = computed(() => userStore.userInfo?.display_name || '老师')

const activeRoomCount = computed(
  () => roomStore.rooms.filter((r) => r.status === 'active').length,
)

const recentRooms = computed(() => roomStore.rooms.slice(0, 5))

function formatDate(dateStr: string) {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleString('zh-CN')
}

onMounted(async () => {
  // 并行加载数据
  await Promise.all([
    roomStore.fetchRooms(1, 10),
    presentationStore.fetchPresentations({ page: 1, page_size: 10 }),
  ])

  // 如果还没有用户信息，获取一次
  if (!userStore.userInfo) {
    userStore.fetchUserInfo()
  }
})
</script>

<style scoped>
.dashboard {
  padding: 24px;
}

.welcome-section {
  margin-bottom: 24px;
}

.welcome-section h2 {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 8px;
}

.welcome-desc {
  font-size: 14px;
  color: #909399;
  margin: 0;
}

.stats-row {
  margin-bottom: 24px;
}

.stat-card {
  cursor: default;
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 16px;
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 4px;
}

.actions-row {
  margin-bottom: 24px;
}

.action-card {
  cursor: pointer;
  transition: transform 0.2s;
}

.action-card:hover {
  transform: translateY(-2px);
}

.action-content {
  display: flex;
  align-items: center;
  gap: 16px;
}

.action-content h3 {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 4px;
}

.action-content p {
  font-size: 13px;
  color: #909399;
  margin: 0;
}

.recent-section {
  margin-bottom: 24px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 600;
}
</style>
