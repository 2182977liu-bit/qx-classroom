<template>
  <div class="presentation-mode" @keydown="handleKeydown">
    <!-- 幻灯片展示区域 -->
    <div class="slide-display">
      <div class="slide-content">
        <div v-if="presentationStore.currentPresentation" class="slide-info">
          <h1>{{ presentationStore.currentPresentation.title }}</h1>
          <p v-if="presentationStore.currentPresentation.description">
            {{ presentationStore.currentPresentation.description }}
          </p>
        </div>

        <div class="slide-placeholder">
          <el-icon :size="80" color="#555"><Document /></el-icon>
          <p>第 {{ currentSlide + 1 }} 页 / 共 {{ totalSlides }} 页</p>
        </div>
      </div>
    </div>

    <!-- 底部控制栏 -->
    <div class="control-bar">
      <div class="control-left">
        <span class="slide-counter">{{ currentSlide + 1 }} / {{ totalSlides }}</span>
      </div>

      <div class="control-center">
        <el-button circle @click="prevSlide" :disabled="currentSlide <= 0">
          <el-icon :size="20"><ArrowLeft /></el-icon>
        </el-button>

        <el-button circle @click="nextSlide" :disabled="currentSlide >= totalSlides - 1">
          <el-icon :size="20"><ArrowRight /></el-icon>
        </el-button>
      </div>

      <div class="control-right">
        <el-button text type="info" @click="handleExit">
          <el-icon><Close /></el-icon>
          退出演示 (Esc)
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Document, ArrowLeft, ArrowRight, Close } from '@element-plus/icons-vue'
import { usePresentationStore } from '@/stores/modules/presentation'
import { useWebSocket } from '@/composables/useWebSocket'

const route = useRoute()
const router = useRouter()
const presentationStore = usePresentationStore()

const presentationId = computed(() => Number(route.params.id))
const currentSlide = ref(0)
const totalSlides = ref(1)

// WebSocket 连接（如果有房间 ID，通过 query 参数传入）
const roomId = computed(() => {
  const id = route.query.room_id
  return id ? Number(id) : null
})

const { send } = useWebSocket(roomId)

/** 上一页 */
function prevSlide() {
  if (currentSlide.value > 0) {
    currentSlide.value--
    syncSlideChange()
  }
}

/** 下一页 */
function nextSlide() {
  if (currentSlide.value < totalSlides.value - 1) {
    currentSlide.value++
    syncSlideChange()
  }
}

/** 键盘快捷键 */
function handleKeydown(e: KeyboardEvent) {
  switch (e.key) {
    case 'ArrowLeft':
    case 'ArrowUp':
      e.preventDefault()
      prevSlide()
      break
    case 'ArrowRight':
    case 'ArrowDown':
    case ' ':
      e.preventDefault()
      nextSlide()
      break
    case 'Escape':
      e.preventDefault()
      handleExit()
      break
  }
}

/** 通过 WebSocket 同步翻页到学生端 */
function syncSlideChange() {
  send('slide_change', {
    presentation_id: presentationId.value,
    current_slide: currentSlide.value,
  })
}

/** 退出演示 */
function handleExit() {
  router.back()
}

// ==================== 生命周期 ====================
onMounted(async () => {
  // 加载课件信息
  await presentationStore.setCurrentPresentation(presentationId.value)
  const p = presentationStore.currentPresentation
  if (p?.slide_count) {
    totalSlides.value = p.slide_count
  }

  // 注册键盘事件
  window.addEventListener('keydown', handleKeydown)
})

onUnmounted(() => {
  window.removeEventListener('keydown', handleKeydown)
  presentationStore.clearCurrentPresentation()
})
</script>

<style scoped>
.presentation-mode {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: #1a1a2e;
  display: flex;
  flex-direction: column;
  z-index: 9999;
}

.slide-display {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px;
}

.slide-content {
  width: 100%;
  max-width: 960px;
  text-align: center;
}

.slide-info h1 {
  font-size: 36px;
  font-weight: 700;
  color: #fff;
  margin: 0 0 16px;
}

.slide-info p {
  font-size: 18px;
  color: #aaa;
  margin: 0;
}

.slide-placeholder {
  margin-top: 60px;
  color: #888;
}

.slide-placeholder p {
  margin-top: 16px;
  font-size: 16px;
}

.control-bar {
  height: 64px;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  backdrop-filter: blur(10px);
}

.control-left,
.control-right {
  width: 160px;
}

.control-right {
  display: flex;
  justify-content: flex-end;
}

.slide-counter {
  font-size: 14px;
  color: #ccc;
}

.control-center {
  display: flex;
  gap: 12px;
}

.control-center .el-button {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 255, 255, 0.2);
  color: #fff;
}

.control-center .el-button:hover {
  background: rgba(255, 255, 255, 0.2);
}

.control-center .el-button.is-disabled {
  opacity: 0.3;
}
</style>
