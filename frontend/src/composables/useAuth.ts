import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/modules/user'

/**
 * 认证守卫 composable
 *
 * - 如果用户未登录，自动跳转到登录页
 * - 返回登录状态、用户信息和退出方法
 */
export function useAuth() {
  const router = useRouter()
  const userStore = useUserStore()

  const isLoggedIn = computed(() => userStore.isLoggedIn)
  const userInfo = computed(() => userStore.userInfo)

  /** 退出登录并跳转到登录页 */
  function logout() {
    userStore.logout()
    router.push('/login')
  }

  /** 如果未登录则跳转到登录页 */
  function requireAuth(): boolean {
    if (!userStore.isLoggedIn) {
      router.push('/login')
      return false
    }
    return true
  }

  return {
    isLoggedIn,
    userInfo,
    logout,
    requireAuth,
  }
}
