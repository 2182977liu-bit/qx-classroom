<template>
  <div class="vote-panel">
    <div class="vote-title">
      <h4>{{ vote.title }}</h4>
      <el-tag v-if="vote.is_multi" size="small" type="warning">多选</el-tag>
    </div>

    <!-- 投票选项及结果 -->
    <div class="vote-options">
      <div v-for="option in vote.options" :key="option.id" class="vote-option">
        <div class="option-header">
          <span class="option-text">{{ option.content }}</span>
          <span class="option-count">{{ option.vote_count }} 票</span>
        </div>
        <el-progress
          :percentage="getPercentage(option.vote_count)"
          :stroke-width="20"
          :text-inside="true"
          :format="() => `${getPercentage(option.vote_count)}%`"
        />
      </div>
    </div>

    <!-- 总投票数 -->
    <div v-if="results" class="vote-total">
      总投票数：{{ results.total_votes }}
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { VoteInfo, VoteResult } from '@/api/modules/interaction'

const props = defineProps<{
  vote: VoteInfo
  results: VoteResult | null
}>()

const totalVotes = computed(() => {
  if (props.results) return props.results.total_votes
  return props.vote.options.reduce((sum, opt) => sum + opt.vote_count, 0)
})

function getPercentage(count: number): number {
  if (totalVotes.value === 0) return 0
  return Math.round((count / totalVotes.value) * 100)
}
</script>

<style scoped>
.vote-panel {
  padding: 4px 0;
}

.vote-title {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 16px;
}

.vote-title h4 {
  font-size: 15px;
  font-weight: 600;
  color: #303133;
  margin: 0;
}

.vote-options {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.vote-option {
  width: 100%;
}

.option-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 4px;
}

.option-text {
  font-size: 14px;
  color: #606266;
}

.option-count {
  font-size: 13px;
  color: #909399;
}

.vote-total {
  margin-top: 16px;
  padding-top: 12px;
  border-top: 1px solid #ebeef5;
  font-size: 13px;
  color: #909399;
  text-align: center;
}
</style>
