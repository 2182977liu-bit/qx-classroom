/**
 * 青心·课堂 - WebSocket 客户端
 * websocket-client.js
 * 
 * 功能:
 * - 自动重连（指数退避）
 * - 心跳保活（30秒间隔）
 * - 事件驱动架构
 */

/**
 * WebSocketClient 类
 * @param {string} url - WebSocket 服务地址
 */
function WebSocketClient(url) {
  this.url = url;
  this.ws = null;
  this.handlers = {};
  this.reconnectAttempts = 0;
  this.maxReconnectAttempts = 10;
  this.reconnectDelay = 1000; // 初始重连延迟 1秒
  this.maxReconnectDelay = 30000; // 最大重连延迟 30秒
  this.heartbeatInterval = 30000; // 心跳间隔 30秒
  this.heartbeatTimer = null;
  this.reconnectTimer = null;
  this.isManualClose = false;
  this.isConnecting = false;
}

/**
 * 建立 WebSocket 连接
 */
WebSocketClient.prototype.connect = function() {
  if (this.ws && (this.ws.readyState === WebSocket.OPEN || this.ws.readyState === WebSocket.CONNECTING)) {
    return;
  }
  
  this.isManualClose = false;
  this.isConnecting = true;
  
  try {
    this.ws = new WebSocket(this.url);
  } catch (e) {
    console.error('[WebSocket] 创建连接失败:', e);
    this._scheduleReconnect();
    return;
  }
  
  var self = this;
  
  this.ws.onopen = function() {
    console.log('[WebSocket] 连接成功');
    self.isConnecting = false;
    self.reconnectAttempts = 0;
    self.reconnectDelay = 1000;
    self._startHeartbeat();
    self._emit('open');
  };
  
  this.ws.onmessage = function(event) {
    try {
      var data = JSON.parse(event.data);
      
      // 处理心跳响应
      if (data.type === 'pong') {
        return;
      }
      
      self._emit('message', data);
      
      // 根据 type 触发特定事件
      if (data.type) {
        self._emit(data.type, data.payload || data);
      }
    } catch (e) {
      console.error('[WebSocket] 解析消息失败:', e);
    }
  };
  
  this.ws.onclose = function(event) {
    console.log('[WebSocket] 连接关闭, code:', event.code, 'reason:', event.reason);
    self.isConnecting = false;
    self._stopHeartbeat();
    self._emit('close', { code: event.code, reason: event.reason });
    
    if (!self.isManualClose) {
      self._scheduleReconnect();
    }
  };
  
  this.ws.onerror = function(event) {
    console.error('[WebSocket] 连接错误');
    self._emit('error', event);
  };
};

/**
 * 发送 JSON 消息
 * @param {string} type - 消息类型
 * @param {Object} [payload] - 消息内容
 */
WebSocketClient.prototype.send = function(type, payload) {
  if (!this.ws || this.ws.readyState !== WebSocket.OPEN) {
    console.warn('[WebSocket] 未连接，无法发送消息');
    return false;
  }
  
  var message = {
    type: type,
    timestamp: Date.now()
  };
  
  if (payload) {
    message.payload = payload;
  }
  
  try {
    this.ws.send(JSON.stringify(message));
    return true;
  } catch (e) {
    console.error('[WebSocket] 发送消息失败:', e);
    return false;
  }
};

/**
 * 注册事件处理器
 * @param {string} eventType - 事件类型
 * @param {Function} callback - 回调函数
 */
WebSocketClient.prototype.on = function(eventType, callback) {
  if (!this.handlers[eventType]) {
    this.handlers[eventType] = [];
  }
  this.handlers[eventType].push(callback);
};

/**
 * 移除事件处理器
 * @param {string} eventType - 事件类型
 * @param {Function} callback - 回调函数
 */
WebSocketClient.prototype.off = function(eventType, callback) {
  if (!this.handlers[eventType]) {
    return;
  }
  
  if (!callback) {
    // 移除该事件的所有处理器
    delete this.handlers[eventType];
    return;
  }
  
  this.handlers[eventType] = this.handlers[eventType].filter(function(fn) {
    return fn !== callback;
  });
  
  if (this.handlers[eventType].length === 0) {
    delete this.handlers[eventType];
  }
};

/**
 * 断开连接
 */
WebSocketClient.prototype.disconnect = function() {
  this.isManualClose = true;
  this._stopHeartbeat();
  this._clearReconnectTimer();
  
  if (this.ws) {
    this.ws.close(1000, '用户主动断开');
    this.ws = null;
  }
};

/**
 * 获取连接状态
 * @returns {boolean}
 */
WebSocketClient.prototype.isConnected = function() {
  return this.ws && this.ws.readyState === WebSocket.OPEN;
};

/**
 * 触发事件（内部方法）
 * @param {string} eventType
 * @param {*} data
 */
WebSocketClient.prototype._emit = function(eventType, data) {
  if (!this.handlers[eventType]) {
    return;
  }
  
  var handlers = this.handlers[eventType].slice();
  for (var i = 0; i < handlers.length; i++) {
    try {
      handlers[i](data);
    } catch (e) {
      console.error('[WebSocket] 事件处理器执行出错:', eventType, e);
    }
  }
};

/**
 * 启动心跳（内部方法）
 */
WebSocketClient.prototype._startHeartbeat = function() {
  var self = this;
  this._stopHeartbeat();
  
  this.heartbeatTimer = setInterval(function() {
    if (self.isConnected()) {
      self.send('ping');
    }
  }, this.heartbeatInterval);
};

/**
 * 停止心跳（内部方法）
 */
WebSocketClient.prototype._stopHeartbeat = function() {
  if (this.heartbeatTimer) {
    clearInterval(this.heartbeatTimer);
    this.heartbeatTimer = null;
  }
};

/**
 * 安排重连（内部方法）- 指数退避策略
 */
WebSocketClient.prototype._scheduleReconnect = function() {
  if (this.reconnectAttempts >= this.maxReconnectAttempts) {
    console.error('[WebSocket] 已达到最大重连次数');
    this._emit('reconnect_failed');
    return;
  }
  
  this.reconnectAttempts++;
  var delay = Math.min(this.reconnectDelay * Math.pow(1.5, this.reconnectAttempts - 1), this.maxReconnectDelay);
  
  console.log('[WebSocket] 将在 ' + Math.round(delay / 1000) + ' 秒后进行第 ' + this.reconnectAttempts + ' 次重连');
  this._emit('reconnecting', { attempt: this.reconnectAttempts, delay: delay });
  
  var self = this;
  this.reconnectTimer = setTimeout(function() {
    self.connect();
  }, delay);
};

/**
 * 清除重连定时器（内部方法）
 */
WebSocketClient.prototype._clearReconnectTimer = function() {
  if (this.reconnectTimer) {
    clearTimeout(this.reconnectTimer);
    this.reconnectTimer = null;
  }
};
