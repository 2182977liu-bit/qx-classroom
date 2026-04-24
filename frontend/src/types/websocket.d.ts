// ============================================
// 青心·课堂 - WebSocket Type Definitions
// ============================================

/** WebSocket 消息类型枚举 */
export type WSMessageType =
  // 连接管理
  | 'connect'
  | 'disconnect'
  | 'ping'
  | 'pong'
  | 'auth'
  | 'auth_result'
  // 课堂管理
  | 'classroom_start'
  | 'classroom_pause'
  | 'classroom_resume'
  | 'classroom_end'
  | 'classroom_join'
  | 'classroom_leave'
  | 'classroom_kick'
  // 签到
  | 'sign_in_start'
  | 'sign_in_end'
  | 'sign_in_submit'
  | 'sign_in_result'
  // 互动
  | 'hand_raise'
  | 'hand_raise_cancel'
  | 'hand_raise_response'
  | 'question_ask'
  | 'question_answer'
  | 'poll_start'
  | 'poll_vote'
  | 'poll_result'
  | 'quiz_start'
  | 'quiz_submit'
  | 'quiz_result'
  // 通知
  | 'notification'
  | 'broadcast'
  // 在线状态
  | 'online_status'
  | 'student_list_update'

/** WebSocket 消息基础结构 */
export interface WSMessage<T = unknown> {
  type: WSMessageType
  timestamp: number
  data: T
}

// ---- 认证消息 ----

export interface WSAuthData {
  token: string
  classroom_id?: string
}

export interface WSAuthResultData {
  success: boolean
  user_id: string
  classroom_id?: string
  message?: string
}

// ---- 课堂消息 ----

export interface WSClassroomActionData {
  classroom_id: string
  operator_id: string
  operator_name: string
  timestamp: string
}

export interface WSClassroomJoinData {
  classroom_id: string
  student: {
    id: string
    real_name: string
    student_id: string
    avatar_url?: string
  }
}

export interface WSClassroomLeaveData {
  classroom_id: string
  student_id: string
  student_name: string
}

export interface WSClassroomKickData {
  classroom_id: string
  student_id: string
  reason?: string
}

// ---- 签到消息 ----

export interface WSSignInStartData {
  classroom_id: string
  sign_in: {
    id: string
    method: string
    sign_in_code?: string
    qrcode_url?: string
    duration: number
  }
}

export interface WSSignInEndData {
  classroom_id: string
  sign_in_id: string
  result: {
    total: number
    signed: number
    unsigned: number[]
  }
}

export interface WSSignInSubmitData {
  sign_in_id: string
  student_id: string
  status: 'success' | 'failed'
  message?: string
}

// ---- 互动消息 ----

export interface WSHandRaiseData {
  classroom_id: string
  student_id: string
  student_name: string
  raised: boolean
  raised_at: string
}

export interface WSQuestionData {
  classroom_id: string
  question: {
    id: string
    student_id: string
    student_name: string
    content: string
    created_at: string
  }
}

export interface WSPollStartData {
  classroom_id: string
  poll: {
    id: string
    title: string
    options: { id: string; content: string }[]
    duration?: number
  }
}

export interface WSPollVoteData {
  classroom_id: string
  poll_id: string
  option_id: string
  student_id: string
}

export interface WSPollResultData {
  classroom_id: string
  poll_id: string
  results: {
    option_id: string
    content: string
    vote_count: number
    percentage: number
  }[]
  total_votes: number
}

export interface WSQuizStartData {
  classroom_id: string
  quiz: {
    id: string
    title: string
    question: string
    options: { id: string; content: string }[]
    duration?: number
  }
}

export interface WSQuizSubmitData {
  classroom_id: string
  quiz_id: string
  option_id: string
  student_id: string
  is_correct: boolean
}

export interface WSQuizResultData {
  classroom_id: string
  quiz_id: string
  correct_option_id: string
  statistics: {
    total: number
    correct: number
    incorrect: number
  }
}

// ---- 通知消息 ----

export interface WSNotificationData {
  id: string
  type: string
  title: string
  content: string
}

export interface WSBroadcastData {
  classroom_id: string
  sender_id: string
  sender_name: string
  content: string
}

// ---- 在线状态 ----

export interface WSOnlineStatusData {
  classroom_id: string
  student_id: string
  is_online: boolean
}

export interface WSStudentListUpdateData {
  classroom_id: string
  students: {
    id: string
    real_name: string
    is_online: boolean
    hand_raised: boolean
  }[]
}

// ---- WebSocket 连接配置 ----

export interface WSConnectionConfig {
  url: string
  reconnectInterval?: number
  maxReconnectAttempts?: number
  heartbeatInterval?: number
  token?: string
  classroomId?: string
}

/** WebSocket 事件回调 */
export interface WSEventHandlers {
  onOpen?: () => void
  onClose?: (event: CloseEvent) => void
  onError?: (event: Event) => void
  onMessage?: (message: WSMessage) => void
  onReconnect?: (attempt: number) => void
  onReconnectFailed?: () => void
}
