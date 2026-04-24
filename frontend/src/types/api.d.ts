// ============================================
// 青心·课堂 - API Type Definitions
// ============================================

// ---- Common ----

/** 通用 API 响应结构 */
export interface ApiResponse<T = unknown> {
  code: number
  message: string
  data: T
}

/** 分页请求参数 */
export interface PaginationParams {
  page: number
  page_size: number
}

/** 分页响应数据 */
export interface PaginatedData<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

/** 排序参数 */
export interface SortParams {
  sort_by?: string
  sort_order?: 'asc' | 'desc'
}

// ---- User / Auth ----

/** 用户角色 */
export type UserRole = 'student' | 'teacher' | 'admin'

/** 用户信息 */
export interface User {
  id: string
  username: string
  real_name: string
  email: string
  role: UserRole
  avatar_url?: string
  student_id?: string
  teacher_id?: string
  is_active: boolean
  created_at: string
  updated_at: string
}

/** 登录请求 */
export interface LoginRequest {
  username: string
  password: string
}

/** 登录响应 */
export interface LoginResponse {
  access_token: string
  token_type: string
  expires_in: number
  user: User
}

/** 注册请求 */
export interface RegisterRequest {
  username: string
  password: string
  real_name: string
  email: string
  role: UserRole
  student_id?: string
}

/** 修改密码请求 */
export interface ChangePasswordRequest {
  old_password: string
  new_password: string
}

// ---- Classroom ----

/** 课堂状态 */
export type ClassroomStatus = 'not_started' | 'in_progress' | 'paused' | 'ended'

/** 课堂信息 */
export interface Classroom {
  id: string
  name: string
  description?: string
  teacher_id: string
  teacher_name: string
  course_code: string
  status: ClassroomStatus
  max_students: number
  current_students: number
  allow_late_join: boolean
  start_time?: string
  end_time?: string
  created_at: string
  updated_at: string
}

/** 创建课堂请求 */
export interface CreateClassroomRequest {
  name: string
  description?: string
  max_students?: number
  allow_late_join?: boolean
}

/** 课堂详情（含学生列表） */
export interface ClassroomDetail extends Classroom {
  students: ClassroomStudent[]
}

/** 课堂中的学生 */
export interface ClassroomStudent {
  id: string
  user_id: string
  real_name: string
  student_id: string
  joined_at: string
  is_online: boolean
  hand_raised: boolean
}

/** 加入课堂请求 */
export interface JoinClassroomRequest {
  course_code: string
}

/** 加入课堂响应 */
export interface JoinClassroomResponse {
  classroom: Classroom
  student: ClassroomStudent
}

// ---- Attendance ----

/** 考勤状态 */
export type AttendanceStatus = 'present' | 'absent' | 'late' | 'early_leave'

/** 考勤记录 */
export interface AttendanceRecord {
  id: string
  classroom_id: string
  student_id: string
  student_name: string
  status: AttendanceStatus
  check_in_time?: string
  check_out_time?: string
  created_at: string
  updated_at: string
}

/** 考勤统计 */
export interface AttendanceStats {
  total: number
  present: number
  absent: number
  late: number
  early_leave: number
  attendance_rate: number
}

// ---- Sign-in (签到) ----

/** 签到方式 */
export type SignInMethod = 'qrcode' | 'number' | 'gps' | 'face'

/** 签到任务 */
export interface SignInTask {
  id: string
  classroom_id: string
  method: SignInMethod
  sign_in_code?: string
  qrcode_url?: string
  duration: number
  start_time: string
  end_time?: string
  is_active: boolean
  signed_count: number
  total_count: number
}

/** 创建签到请求 */
export interface CreateSignInRequest {
  classroom_id: string
  method: SignInMethod
  duration?: number
}

/** 学生签到请求 */
export interface StudentSignInRequest {
  sign_in_id: string
  sign_in_code?: string
  location?: GeoLocation
}

/** 地理位置 */
export interface GeoLocation {
  latitude: number
  longitude: number
  accuracy?: number
}

// ---- Interaction (互动) ----

/** 互动类型 */
export type InteractionType = 'question' | 'poll' | 'quiz' | 'discussion'

/** 互动任务 */
export interface Interaction {
  id: string
  classroom_id: string
  type: InteractionType
  title: string
  content?: string
  options?: InteractionOption[]
  is_active: boolean
  created_at: string
  ended_at?: string
}

/** 互动选项 */
export interface InteractionOption {
  id: string
  content: string
  vote_count: number
}

/** 互动回答 */
export interface InteractionAnswer {
  id: string
  interaction_id: string
  student_id: string
  option_id?: string
  content?: string
  created_at: string
}

/** 举手请求 */
export interface HandRaiseRequest {
  classroom_id: string
}

/** 举手响应 */
export interface HandRaiseResponse {
  student_id: string
  raised: boolean
  raised_at: string
}

// ---- File / Resource ----

/** 文件类型 */
export type ResourceType = 'slide' | 'document' | 'image' | 'video' | 'other'

/** 资源文件 */
export interface Resource {
  id: string
  classroom_id: string
  name: string
  type: ResourceType
  file_url: string
  file_size: number
  uploaded_by: string
  created_at: string
}

// ---- Notification ----

/** 通知类型 */
export type NotificationType = 'system' | 'classroom' | 'attendance' | 'interaction'

/** 通知 */
export interface Notification {
  id: string
  user_id: string
  type: NotificationType
  title: string
  content: string
  is_read: boolean
  created_at: string
}

// ---- Dashboard ----

/** 教师仪表盘统计 */
export interface TeacherDashboard {
  total_classrooms: number
  active_classrooms: number
  total_students: number
  today_attendance_rate: number
  recent_classrooms: Classroom[]
}

/** 学生仪表盘统计 */
export interface StudentDashboard {
  total_classrooms: number
  today_classes: Classroom[]
  attendance_rate: number
  recent_notifications: Notification[]
}
