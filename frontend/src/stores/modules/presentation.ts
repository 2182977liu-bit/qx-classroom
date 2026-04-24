import { defineStore } from 'pinia'
import { ref } from 'vue'
import {
  createPresentation as createPresentationApi,
  getPresentations as getPresentationsApi,
  getPresentationDetail as getPresentationDetailApi,
  type CreatePresentationParams,
  type PresentationInfo,
  type PresentationQueryParams,
} from '@/api/modules/presentation'

export const usePresentationStore = defineStore('presentation', () => {
  // ==================== State ====================
  const presentations = ref<PresentationInfo[]>([])
  const total = ref(0)
  const currentPresentation = ref<PresentationInfo | null>(null)

  // ==================== Actions ====================

  /** 获取课件列表 */
  async function fetchPresentations(params?: PresentationQueryParams) {
    const res = await getPresentationsApi(params)
    presentations.value = res.items
    total.value = res.total
  }

  /** 创建课件 */
  async function createPresentation(data: CreatePresentationParams) {
    const res = await createPresentationApi(data)
    presentations.value.unshift(res)
    return res
  }

  /** 设置当前课件 */
  async function setCurrentPresentation(id: number) {
    const res = await getPresentationDetailApi(id)
    currentPresentation.value = res
  }

  /** 清空当前课件 */
  function clearCurrentPresentation() {
    currentPresentation.value = null
  }

  return {
    presentations,
    total,
    currentPresentation,
    fetchPresentations,
    createPresentation,
    setCurrentPresentation,
    clearCurrentPresentation,
  }
})
