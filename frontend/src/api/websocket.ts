type EventCallback = (payload: any) => void

interface EventMap {
  [event: string]: Set<EventCallback>
}

/**
 * QX WebSocket 客户端
 *
 * 功能：
 * - 自动重连（指数退避，最多 5 次）
 * - 心跳检测（每 30 秒）
 * - 事件订阅 / 取消
 */
export class QXWebSocket {
  private ws: WebSocket | null = null
  private url = ''
  private token = ''
  private retries = 0
  private maxRetries = 5
  private heartbeatTimer: ReturnType<typeof setInterval> | null = null
  private reconnectTimer: ReturnType<typeof setTimeout> | null = null
  private events: EventMap = {}
  private _isConnected = false

  /** 当前是否已连接 */
  get isConnected(): boolean {
    return this._isConnected
  }

  /** 建立 WebSocket 连接 */
  connect(url: string, token: string): void {
    this.url = url
    this.token = token
    this.retries = 0
    this._createConnection()
  }

  /** 发送 JSON 消息 */
  send(type: string, payload: Record<string, unknown> = {}): void {
    if (!this.ws || this.ws.readyState !== WebSocket.OPEN) {
      console.warn('[QXWebSocket] 未连接，无法发送消息')
      return
    }
    this.ws.send(JSON.stringify({ type, ...payload }))
  }

  /** 注册事件处理器 */
  on(type: string, callback: EventCallback): void {
    if (!this.events[type]) {
      this.events[type] = new Set()
    }
    this.events[type].add(callback)
  }

  /** 移除事件处理器 */
  off(type: string, callback: EventCallback): void {
    this.events[type]?.delete(callback)
  }

  /** 断开连接 */
  disconnect(): void {
    this._clearTimers()
    this.retries = this.maxRetries // 阻止自动重连
    if (this.ws) {
      this.ws.close()
      this.ws = null
    }
    this._isConnected = false
  }

  // ==================== 内部方法 ====================

  private _createConnection(): void {
    const fullUrl = `${this.url}?token=${encodeURIComponent(this.token)}`
    this.ws = new WebSocket(fullUrl)

    this.ws.onopen = () => {
      console.log('[QXWebSocket] 连接成功')
      this._isConnected = true
      this.retries = 0
      this._startHeartbeat()
      this._emit('connected', null)
    }

    this.ws.onmessage = (event: MessageEvent) => {
      try {
        const msg = JSON.parse(event.data as string)
        this._emit(msg.type, msg.data ?? msg)
      } catch {
        console.warn('[QXWebSocket] 消息解析失败', event.data)
      }
    }

    this.ws.onclose = (event: CloseEvent) => {
      console.log('[QXWebSocket] 连接关闭', event.code, event.reason)
      this._isConnected = false
      this._clearTimers()
      this._emit('disconnected', { code: event.code, reason: event.reason })
      this._tryReconnect()
    }

    this.ws.onerror = (event: Event) => {
      console.error('[QXWebSocket] 连接错误', event)
      this._emit('error', event)
    }
  }

  private _tryReconnect(): void {
    if (this.retries >= this.maxRetries) {
      console.warn('[QXWebSocket] 已达到最大重连次数')
      this._emit('reconnect_failed', null)
      return
    }

    const delay = Math.min(1000 * Math.pow(2, this.retries), 30000) // 最大 30 秒
    this.retries++
    console.log(`[QXWebSocket] ${delay}ms 后进行第 ${this.retries} 次重连...`)

    this.reconnectTimer = setTimeout(() => {
      this._createConnection()
    }, delay)
  }

  private _startHeartbeat(): void {
    this.heartbeatTimer = setInterval(() => {
      if (this.ws?.readyState === WebSocket.OPEN) {
        this.ws.send(JSON.stringify({ type: 'ping' }))
      }
    }, 30000)
  }

  private _clearTimers(): void {
    if (this.heartbeatTimer) {
      clearInterval(this.heartbeatTimer)
      this.heartbeatTimer = null
    }
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer)
      this.reconnectTimer = null
    }
  }

  private _emit(type: string, payload: any): void {
    this.events[type]?.forEach((cb) => {
      try {
        cb(payload)
      } catch (err) {
        console.error(`[QXWebSocket] 事件处理器错误 (${type})`, err)
      }
    })
  }
}

/** 全局 WebSocket 单例 */
export const qxWebSocket = new QXWebSocket()
