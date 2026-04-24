import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login as loginApi, register as registerApi, getUserInfo, type LoginParams, type RegisterParams, type UserInfo } from '@/api/modules/auth'

export const useUserStore = defineStore('user', () => {
  // ==================== State ====================
  const token = ref<string>(localStorage.getItem('token') || '')
  const userInfo = ref<UserInfo | null>(null)

  const isLoggedIn = computed(() => !!token.value)

  // ==================== Actions ====================

  /** 登录 */
  async function login(params: LoginParams) {
    const res = await loginApi(params)
    token.value = res.token
    userInfo.value = res.user
    localStorage.setItem('token', res.token)
  }

  /** 注册 */
  async function register(params: RegisterParams) {
    await registerApi(params)
  }

  /** 退出登录 */
  function logout() {
    token.value = ''
    userInfo.value = null
    localStorage.removeItem('token')
  }

  /** 获取当前用户信息 */
  async function fetchUserInfo() {
    const res = await getUserInfo()
    userInfo.value = res
  }

  return {
    token,
    userInfo,
    isLoggedIn,
    login,
    register,
    logout,
    fetchUserInfo,
  }
})
