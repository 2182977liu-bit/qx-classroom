import request from '../index'

/** 创建房间参数 */
export interface CreateRoomParams {
  title: string
  subject?: string
  max_students?: number
}

/** 房间信息 */
export interface RoomInfo {
  id: number
  title: string
  room_code: string
  subject?: string
  max_students: number
  status: 'active' | 'closed'
  teacher_id: number
  teacher_name: string
  online_count: number
  created_at: string
  closed_at?: string
}

/** 分页响应 */
export interface PaginatedResult<T> {
  items: T[]
  total: number
  page: number
  page_size: number
}

/** 创建房间 */
export function createRoom(data: CreateRoomParams) {
  return request.post<unknown, RoomInfo>('/api/v1/rooms/', data)
}

/** 获取房间列表 */
export function getRooms(page = 1, pageSize = 20) {
  return request.get<unknown, PaginatedResult<RoomInfo>>('/api/v1/rooms/', {
    params: { page, page_size: pageSize },
  })
}

/** 获取房间详情 */
export function getRoomDetail(id: number) {
  return request.get<unknown, RoomInfo>(`/api/v1/rooms/${id}`)
}

/** 关闭房间 */
export function closeRoom(id: number) {
  return request.post<unknown, void>(`/api/v1/rooms/${id}/close`)
}

/** 加入房间 */
export function joinRoom(roomCode: string) {
  return request.post<unknown, RoomInfo>('/api/v1/rooms/join', { room_code: roomCode })
}
