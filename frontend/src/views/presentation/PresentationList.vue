<template>
  <div class="presentation-list">
    <div class="page-header">
      <h2>课件库</h2>
      <el-button type="primary" @click="router.push('/presentations/create')">
        <el-icon><Plus /></el-icon>
        创建课件
      </el-button>
    </div>

    <!-- 筛选栏 -->
    <el-card shadow="never" class="filter-card">
      <el-form :inline="true" :model="filters">
        <el-form-item label="年级">
          <el-select v-model="filters.grade" placeholder="全部" clearable @change="handleSearch">
            <el-option label="一年级" value="一年级" />
            <el-option label="二年级" value="二年级" />
            <el-option label="三年级" value="三年级" />
            <el-option label="四年级" value="四年级" />
            <el-option label="五年级" value="五年级" />
            <el-option label="六年级" value="六年级" />
            <el-option label="七年级" value="七年级" />
            <el-option label="八年级" value="八年级" />
            <el-option label="九年级" value="九年级" />
            <el-option label="高一" value="高一" />
            <el-option label="高二" value="高二" />
            <el-option label="高三" value="高三" />
          </el-select>
        </el-form-item>
        <el-form-item label="科目">
          <el-select v-model="filters.subject" placeholder="全部" clearable @change="handleSearch">
            <el-option label="语文" value="语文" />
            <el-option label="数学" value="数学" />
            <el-option label="英语" value="英语" />
            <el-option label="物理" value="物理" />
            <el-option label="化学" value="化学" />
            <el-option label="生物" value="生物" />
            <el-option label="历史" value="历史" />
            <el-option label="地理" value="地理" />
            <el-option label="政治" value="政治" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键词">
          <el-input
            v-model="filters.keyword"
            placeholder="搜索课件名称"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 课件网格 -->
    <div v-loading="loading" class="presentation-grid">
      <el-empty v-if="!loading && presentationStore.presentations.length === 0" description="暂无课件" />

      <el-row v-else :gutter="16">
        <el-col
          v-for="item in presentationStore.presentations"
          :key="item.id"
          :xs="24"
          :sm="12"
          :md="8"
          :lg="6"
        >
          <el-card shadow="hover" class="presentation-card" @click="handleEdit(item)">
            <!-- 缩略图 -->
            <div class="card-thumbnail">
              <el-image
                v-if="item.thumbnail_url"
                :src="item.thumbnail_url"
                fit="cover"
                class="thumbnail-img"
              />
              <div v-else class="thumbnail-placeholder">
                <el-icon :size="40" color="#c0c4cc"><Document /></el-icon>
              </div>
              <el-tag
                v-if="item.is_public"
                class="public-tag"
                type="success"
                size="small"
              >
                公开
              </el-tag>
            </div>

            <!-- 课件信息 -->
            <div class="card-info">
              <h3 class="card-title">{{ item.title }}</h3>
              <p class="card-desc">{{ item.description || '暂无描述' }}</p>
              <div class="card-meta">
                <span v-if="item.grade">{{ item.grade }}</span>
                <span v-if="item.subject">{{ item.subject }}</span>
                <span>{{ item.slide_count || 0 }} 页</span>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- 分页 -->
    <div v-if="presentationStore.total > pageSize" class="pagination-wrapper">
      <el-pagination
        v-model:current-page="currentPage"
        :page-size="pageSize"
        :total="presentationStore.total"
        layout="prev, pager, next"
        @current-change="handlePageChange"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Plus, Document } from '@element-plus/icons-vue'
import { usePresentationStore } from '@/stores/modules/presentation'
import type { PresentationInfo } from '@/api/modules/presentation'

const router = useRouter()
const presentationStore = usePresentationStore()

const loading = ref(false)
const currentPage = ref(1)
const pageSize = 12

const filters = reactive({
  grade: '',
  subject: '',
  keyword: '',
})

async function fetchPresentations() {
  loading.value = true
  try {
    await presentationStore.fetchPresentations({
      page: currentPage.value,
      page_size: pageSize,
      grade: filters.grade || undefined,
      subject: filters.subject || undefined,
      keyword: filters.keyword || undefined,
    })
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  currentPage.value = 1
  fetchPresentations()
}

function handlePageChange(page: number) {
  currentPage.value = page
  fetchPresentations()
}

function handleEdit(item: PresentationInfo) {
  router.push(`/presentations/${item.id}/edit`)
}

onMounted(() => {
  fetchPresentations()
})
</script>

<style scoped>
.presentation-list {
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

.presentation-grid {
  min-height: 200px;
}

.presentation-card {
  margin-bottom: 16px;
  cursor: pointer;
  transition: transform 0.2s;
}

.presentation-card:hover {
  transform: translateY(-2px);
}

.card-thumbnail {
  position: relative;
  height: 160px;
  background: #f5f7fa;
  border-radius: 4px;
  overflow: hidden;
  margin: -20px -20px 16px;
}

.thumbnail-img {
  width: 100%;
  height: 100%;
}

.thumbnail-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.public-tag {
  position: absolute;
  top: 8px;
  right: 8px;
}

.card-title {
  font-size: 15px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 6px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.card-desc {
  font-size: 13px;
  color: #909399;
  margin: 0 0 8px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.card-meta {
  display: flex;
  gap: 8px;
  font-size: 12px;
  color: #c0c4cc;
}

.pagination-wrapper {
  display: flex;
  justify-content: center;
  margin-top: 24px;
}
</style>
