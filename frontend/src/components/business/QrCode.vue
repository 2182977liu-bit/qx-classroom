<template>
  <div class="qr-code-wrapper">
    <canvas ref="canvasRef" :width="size" :height="size" />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import QRCode from 'qrcode'

const props = withDefaults(
  defineProps<{
    value: string
    size?: number
    color?: {
      dark?: string
      light?: string
    }
  }>(),
  {
    size: 160,
    color: () => ({
      dark: '#000000',
      light: '#ffffff',
    }),
  },
)

const canvasRef = ref<HTMLCanvasElement>()

async function generateQRCode() {
  if (!canvasRef.value || !props.value) return

  try {
    await QRCode.toCanvas(canvasRef.value, props.value, {
      width: props.size,
      margin: 2,
      color: props.color,
    })
  } catch (err) {
    console.error('生成二维码失败:', err)
  }
}

onMounted(() => {
  generateQRCode()
})

watch(
  () => props.value,
  () => {
    generateQRCode()
  },
)
</script>

<style scoped>
.qr-code-wrapper {
  display: inline-block;
}

.qr-code-wrapper canvas {
  display: block;
}
</style>
