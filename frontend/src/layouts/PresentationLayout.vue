<template>
  <div class="presentation-layout">
    <router-view />
  </div>
</template>

<script setup lang="ts">
/**
 * 演示模式布局
 *
 * - 全屏展示，无侧边栏、无顶部导航
 * - 深色背景
 * - 仅包含课件内容 + 最小化控制
 */
</script>

<style scoped>
.presentation-layout {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: #1a1a2e;
  z-index: 9998;
  overflow: hidden;
}
</style>
