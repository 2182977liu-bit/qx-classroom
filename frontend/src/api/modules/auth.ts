import request from '../index'

/** 登录参数 */
export interface LoginParams {
  email: string
  password: string
}

/** 登录响应 */
export interface LoginResult {
  token: string
  user: {
    id: number
    email: string
    display_name: string
    role: string
  }
}

/** 注册参数 */
export interface RegisterParams {
  email: string
  password: string
  display_name: string
}

/** 用户信息 */
export interface UserInfo {
  id: number
  email: string
  display_name: string
  role: string
  avatar?: string
  created_at: string
}

/** 用户登录 */
export function login(data: LoginParams) {
  return request.post<unknown, LoginResult>('/api/v1/auth/login', data)
}

/** 用户注册 */
export function register(data: RegisterParams) {
  return request.post<unknown, void>('/api/v1/auth/register', data)
}

/** 获取当前用户信息 */
export function getUserInfo() {
  return request.get<unknown, UserInfo>('/api/v1/users/me')
}
