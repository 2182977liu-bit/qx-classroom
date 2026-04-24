import request from '../index'

/** 问题信息 */
export interface QuestionInfo {
  id: number
  room_id: number
  student_id: number
  student_name: string
  content: string
  status: 'pending' | 'approved' | 'rejected' | 'displayed'
  created_at: string
}

/** 投票参数 */
export interface SubmitVoteParams {
  question_id?: number
  title: string
  options: string[]
  is_multi?: boolean
}

/** 投票信息 */
export interface VoteInfo {
  id: number
  room_id: number
  title: string
  options: VoteOption[]
  is_multi: boolean
  created_at: string
}

/** 投票选项 */
export interface VoteOption {
  id: number
  content: string
  vote_count: number
}

/** 投票结果 */
export interface VoteResult {
  vote: VoteInfo
  total_votes: number
  options: VoteOption[]
}

/** 提交问题 */
export function submitQuestion(roomId: number, content: string) {
  return request.post<unknown, QuestionInfo>(`/api/v1/rooms/${roomId}/questions`, { content })
}

/** 获取问题列表 */
export function getQuestions(roomId: number, status?: string) {
  return request.get<unknown, QuestionInfo[]>(`/api/v1/rooms/${roomId}/questions`, {
    params: status ? { status } : undefined,
  })
}

/** 通过问题 */
export function approveQuestion(roomId: number, questionId: number) {
  return request.patch<unknown, QuestionInfo>(
    `/api/v1/rooms/${roomId}/questions/${questionId}/approve`,
  )
}

/** 拒绝问题 */
export function rejectQuestion(roomId: number, questionId: number) {
  return request.patch<unknown, QuestionInfo>(
    `/api/v1/rooms/${roomId}/questions/${questionId}/reject`,
  )
}

/** 展示问题 */
export function displayQuestion(roomId: number, questionId: number) {
  return request.patch<unknown, QuestionInfo>(
    `/api/v1/rooms/${roomId}/questions/${questionId}/display`,
  )
}

/** 发起投票 */
export function submitVote(roomId: number, data: SubmitVoteParams) {
  return request.post<unknown, VoteInfo>(`/api/v1/rooms/${roomId}/votes`, data)
}

/** 获取投票结果 */
export function getVoteResults(roomId: number, voteId: number) {
  return request.get<unknown, VoteResult>(`/api/v1/rooms/${roomId}/votes/${voteId}/results`)
}
