import { ref, watch, onUnmounted, type Ref } from 'vue'
import { QXWebSocket, type EventCallback } from '@/api/websocket'
import { useUserStore } from '@/stores/modules/user'

/**
 * WebSocket 连接管理 composable
 *
 * - 根据房间 ID 自动连接 / 断开
 * - 提供发送消息和事件订阅能力
 */
export function useWebSocket(roomId: Ref<number | null | undefined>) {
  const userStore = useUserStore()
  const ws = ref<QXWebSocket | null>(null)
  const isConnected = ref(false)

  /** 建立连接 */
  function connect() {
    if (!roomId.value) return

    // 先断开旧连接
    disconnect()

    const wsUrl = import.meta.env.VITE_WS_BASE_URL || ''
    const token = userStore.token

    if (!token) {
      console.warn('[useWebSocket] 未登录，无法建立 WebSocket 连接')
      return
    }

    const socket = new QXWebSocket()
    socket.on('connected', () => {
      isConnected.value = true
    })
    socket.on('disconnected', () => {
      isConnected.value = false
    })
    socket.connect(wsUrl, token)
    ws.value = socket
  }

  /** 断开连接 */
  function disconnect() {
    if (ws.value) {
      ws.value.disconnect()
      ws.value = null
      isConnected.value = false
    }
  }

  /** 发送消息 */
  function send(type: string, payload: Record<string, unknown> = {}) {
    ws.value?.send(type, payload)
  }

  /** 注册事件处理器 */
  function on(type: string, callback: EventCallback) {
    ws.value?.on(type, callback)
  }

  /** 移除事件处理器 */
  function off(type: string, callback: EventCallback) {
    ws.value?.off(type, callback)
  }

  // 监听房间 ID 变化，自动连接 / 断开
  watch(
    roomId,
    (newId) => {
      if (newId) {
        connect()
      } else {
        disconnect()
      }
    },
    { immediate: true },
  )

  // 组件卸载时断开连接
  onUnmounted(() => {
    disconnect()
  })

  return {
    isConnected,
    send,
    on,
    off,
  }
}
