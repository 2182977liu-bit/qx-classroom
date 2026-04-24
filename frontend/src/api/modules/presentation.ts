import request from '../index'

/** 创建课件参数 */
export interface CreatePresentationParams {
  title: string
  description?: string
  grade?: string
  subject?: string
  is_public?: boolean
  file?: File
}

/** 课件信息 */
export interface PresentationInfo {
  id: number
  title: string
  description?: string
  grade?: string
  subject?: string
  is_public: boolean
  file_url?: string
  thumbnail_url?: string
  slide_count?: number
  teacher_id: number
  teacher_name: string
  created_at: string
  updated_at: string
}

/** 课件列表查询参数 */
export interface PresentationQueryParams {
  page?: number
  page_size?: number
  grade?: string
  subject?: string
  keyword?: string
}

/** 分页响应 */
export interface PaginatedResult<T> {
  items: T[]
  total: number
  page: number
  page_size: number
}

/** 创建课件 */
export function createPresentation(data: CreatePresentationParams) {
  const formData = new FormData()
  Object.entries(data).forEach(([key, value]) => {
    if (value !== undefined && value !== null) {
      formData.append(key, value)
    }
  })
  return request.post<unknown, PresentationInfo>('/api/v1/presentations/', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

/** 获取课件列表 */
export function getPresentations(params?: PresentationQueryParams) {
  return request.get<unknown, PaginatedResult<PresentationInfo>>('/api/v1/presentations/', {
    params,
  })
}

/** 获取课件详情 */
export function getPresentationDetail(id: number) {
  return request.get<unknown, PresentationInfo>(`/api/v1/presentations/${id}`)
}
