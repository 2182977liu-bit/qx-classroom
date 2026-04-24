import { ref } from 'vue'

/**
 * 通用异步请求 composable
 *
 * - 封装 loading / error 状态
 * - 返回 run 方法用于手动触发请求
 */
export function useRequest<T = unknown>(
  requestFn: (...args: any[]) => Promise<T>,
) {
  const data = ref<T | null>(null) as Ref<T | null>
  const loading = ref(false)
  const error = ref<Error | null>(null)

  /** 执行请求 */
  async function run(...args: any[]): Promise<T | null> {
    loading.value = true
    error.value = null

    try {
      const result = await requestFn(...args)
      data.value = result
      return result
    } catch (err: any) {
      error.value = err
      return null
    } finally {
      loading.value = false
    }
  }

  /** 重置状态 */
  function reset() {
    data.value = null
    loading.value = false
    error.value = null
  }

  return {
    data,
    loading,
    error,
    run,
    reset,
  }
}
