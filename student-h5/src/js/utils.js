/**
 * 青心·课堂 - 工具函数
 * utils.js
 */

/**
 * 获取 URL 查询参数
 * @param {string} name - 参数名
 * @returns {string|null} 参数值
 */
function getUrlParam(name) {
  const params = new URLSearchParams(window.location.search);
  return params.get(name);
}

/**
 * 格式化时间戳
 * @param {string|number|Date} dateStr - 时间戳或日期字符串
 * @returns {string} 格式化后的时间字符串
 */
function formatTime(dateStr) {
  if (!dateStr) return '';
  
  const date = new Date(dateStr);
  if (isNaN(date.getTime())) return '';
  
  const now = new Date();
  const diff = now - date;
  
  // 1分钟内
  if (diff < 60 * 1000) {
    return '刚刚';
  }
  
  // 1小时内
  if (diff < 60 * 60 * 1000) {
    const minutes = Math.floor(diff / (60 * 1000));
    return minutes + '分钟前';
  }
  
  // 今天
  if (date.toDateString() === now.toDateString()) {
    const hours = date.getHours().toString().padStart(2, '0');
    const minutes = date.getMinutes().toString().padStart(2, '0');
    return hours + ':' + minutes;
  }
  
  // 其他
  const month = (date.getMonth() + 1).toString().padStart(2, '0');
  const day = date.getDate().toString().padStart(2, '0');
  const hours = date.getHours().toString().padStart(2, '0');
  const minutes = date.getMinutes().toString().padStart(2, '0');
  return month + '-' + day + ' ' + hours + ':' + minutes;
}

/**
 * 生成匿名学生名称
 * 使用可爱的动物名称
 * @returns {string} 随机匿名名称
 */
function generateAnonymousName() {
  const adjectives = [
    '快乐的', '聪明的', '活泼的', '可爱的', '勇敢的',
    '好奇的', '认真的', '安静的', '温柔的', '阳光的',
    '开心的', '善良的', '勤劳的', '诚实的', '友好的'
  ];
  
  const animals = [
    '小猫', '小狗', '小兔', '小熊', '小鸟',
    '小鱼', '小虎', '小龙', '小鹿', '小马',
    '小猴', '小象', '小企鹅', '小熊猫', '小海豚'
  ];
  
  const adj = adjectives[Math.floor(Math.random() * adjectives.length)];
  const animal = animals[Math.floor(Math.random() * animals.length)];
  
  return adj + animal;
}

/**
 * 显示 Toast 通知
 * @param {string} message - 消息内容
 * @param {string} type - 类型: 'success' | 'error' | 'warning' | 'info'
 * @param {number} duration - 显示时长(毫秒)，默认2000
 */
function showToast(message, type, duration) {
  type = type || 'info';
  duration = duration || 2000;
  
  // 移除已有的 toast
  var existing = document.querySelector('.toast');
  if (existing) {
    existing.remove();
  }
  
  var toast = document.createElement('div');
  toast.className = 'toast ' + type;
  toast.textContent = message;
  document.body.appendChild(toast);
  
  setTimeout(function() {
    if (toast.parentNode) {
      toast.parentNode.removeChild(toast);
    }
  }, duration);
}

/**
 * 防抖函数
 * @param {Function} fn - 要防抖的函数
 * @param {number} delay - 延迟时间(毫秒)
 * @returns {Function}
 */
function debounce(fn, delay) {
  var timer = null;
  return function() {
    var context = this;
    var args = arguments;
    if (timer) clearTimeout(timer);
    timer = setTimeout(function() {
      fn.apply(context, args);
    }, delay);
  };
}

/**
 * 节流函数
 * @param {Function} fn - 要节流的函数
 * @param {number} interval - 间隔时间(毫秒)
 * @returns {Function}
 */
function throttle(fn, interval) {
  var lastTime = 0;
  return function() {
    var now = Date.now();
    if (now - lastTime >= interval) {
      lastTime = now;
      fn.apply(this, arguments);
    }
  };
}

/**
 * 生成简单的唯一 ID
 * @returns {string}
 */
function generateId() {
  return Date.now().toString(36) + Math.random().toString(36).substr(2, 9);
}

/**
 * 转义 HTML 特殊字符，防止 XSS
 * @param {string} str - 原始字符串
 * @returns {string} 转义后的字符串
 */
function escapeHtml(str) {
  if (!str) return '';
  var div = document.createElement('div');
  div.textContent = str;
  return div.innerHTML;
}
