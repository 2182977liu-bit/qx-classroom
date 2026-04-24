/**
 * 青心·课堂 - REST API 辅助模块
 * api.js
 */

var API_BASE = '';

/**
 * 通用请求方法
 * @param {string} method - HTTP 方法: GET, POST, PUT, DELETE
 * @param {string} path - API 路径
 * @param {Object} [data] - 请求体数据
 * @returns {Promise<Object>} 响应数据
 */
async function request(method, path, data) {
  var options = {
    method: method,
    headers: {
      'Content-Type': 'application/json'
    }
  };
  
  if (data && method !== 'GET') {
    options.body = JSON.stringify(data);
  }
  
  var url = API_BASE + path;
  
  try {
    var response = await fetch(url, options);
    var result = await response.json();
    
    if (!response.ok) {
      throw new Error(result.message || result.error || '请求失败');
    }
    
    return result;
  } catch (error) {
    if (error.name === 'TypeError' && error.message.includes('fetch')) {
      throw new Error('网络连接失败，请检查网络后重试');
    }
    throw error;
  }
}

/**
 * 加入课堂
 * @param {string} roomCode - 6位房间号
 * @returns {Promise<Object>} { room_id, room_code, room_title, ... }
 */
async function joinRoom(roomCode) {
  return request('POST', '/api/v1/rooms/join', {
    room_code: roomCode
  });
}

/**
 * 提交匿名问题
 * @param {string} roomId - 房间 ID
 * @param {string} content - 问题内容
 * @returns {Promise<Object>} 提交的问题数据
 */
async function submitQuestion(roomId, content) {
  return request('POST', '/api/v1/rooms/' + roomId + '/questions', {
    content: content
  });
}

/**
 * 获取已展示的问题列表
 * @param {string} roomId - 房间 ID
 * @returns {Promise<Array>} 问题列表
 */
async function getQuestions(roomId) {
  return request('GET', '/api/v1/rooms/' + roomId + '/questions');
}

/**
 * 提交投票
 * @param {string} roomId - 房间 ID
 * @param {Object} data - { vote_id, option_id }
 * @returns {Promise<Object>} 投票结果
 */
async function submitVote(roomId, data) {
  return request('POST', '/api/v1/rooms/' + roomId + '/votes/' + data.vote_id + '/cast', {
    option_id: data.option_id
  });
}

/**
 * 获取投票结果
 * @param {string} roomId - 房间 ID
 * @param {string} voteId - 投票 ID
 * @returns {Promise<Object>} 投票结果数据
 */
async function getVoteResults(roomId, voteId) {
  return request('GET', '/api/v1/rooms/' + roomId + '/votes/' + voteId + '/results');
}

/**
 * 获取当前活跃投票
 * @param {string} roomId - 房间 ID
 * @returns {Promise<Object|null>} 当前活跃投票
 */
async function getActiveVote(roomId) {
  return request('GET', '/api/v1/rooms/' + roomId + '/votes/active');
}

/**
 * 发送表情反应
 * @param {string} roomId - 房间 ID
 * @param {string} emoji - 表情符号
 * @returns {Promise<Object>}
 */
async function sendReaction(roomId, emoji) {
  return request('POST', '/api/v1/rooms/' + roomId + '/reactions', {
    emoji: emoji
  });
}

/**
 * 离开课堂
 * @param {string} roomId - 房间 ID
 * @returns {Promise<Object>}
 */
async function leaveRoom(roomId) {
  return request('POST', '/api/v1/rooms/' + roomId + '/leave');
}
