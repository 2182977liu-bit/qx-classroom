<template>
  <div class="room-list">
    <div class="page-header">
      <h2>教室列表</h2>
      <el-button type="primary" @click="router.push('/rooms/create')">
        <el-icon><Plus /></el-icon>
        创建教室
      </el-button>
    </div>

    <!-- 筛选栏 -->
    <el-card shadow="never" class="filter-card">
      <el-form :inline="true" :model="filters">
        <el-form-item label="状态">
          <el-select v-model="filters.status" placeholder="全部" clearable @change="handleSearch">
            <el-option label="进行中" value="active" />
            <el-option label="已关闭" value="closed" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键词">
          <el-input
            v-model="filters.keyword"
            placeholder="搜索教室名称"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 教室列表 -->
    <div v-loading="loading" class="room-grid">
      <el-empty v-if="!loading && roomStore.rooms.length === 0" description="暂无教室" />

      <el-row v-else :gutter="16">
        <el-col
          v-for="room in roomStore.rooms"
          :key="room.id"
          :xs="24"
          :sm="12"
          :md="8"
          :lg="6"
        >
          <RoomCard :room="room" @click="router.push(`/rooms/${room.id}`)" />
        </el-col>
      </el-row>
    </div>

    <!-- 分页 -->
    <div v-if="roomStore.total > pageSize" class="pagination-wrapper">
      <el-pagination
        v-model:current-page="currentPage"
        :page-size="pageSize"
        :total="roomStore.total"
        layout="prev, pager, next"
        @current-change="handlePageChange"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Plus } from '@element-plus/icons-vue'
import { useRoomStore } from '@/stores/modules/room'
import RoomCard from '@/components/business/RoomCard.vue'

const router = useRouter()
const roomStore = useRoomStore()

const loading = ref(false)
const currentPage = ref(1)
const pageSize = 12

const filters = reactive({
  status: '',
  keyword: '',
})

async function fetchRooms() {
  loading.value = true
  try {
    await roomStore.fetchRooms(currentPage.value, pageSize)
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  currentPage.value = 1
  fetchRooms()
}

function handlePageChange(page: number) {
  currentPage.value = page
  fetchRooms()
}

onMounted(() => {
  fetchRooms()
})
</script>

<style scoped>
.room-list {
  padding: 24px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.page-header h2 {
  font-size: 22px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

.filter-card {
  margin-bottom: 20px;
}

.room-grid {
  min-height: 200px;
}

.pagination-wrapper {
  display: flex;
  justify-content: center;
  margin-top: 24px;
}
</style>
