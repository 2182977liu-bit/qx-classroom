import type { NavigationGuardNext, RouteLocationNormalized } from 'vue-router'

/**
 * 认证守卫
 *
 * 检查路由是否需要登录，未登录则跳转到登录页。
 * 已登录用户访问登录 / 注册页时自动跳转到工作台。
 */
export function authGuard(
  to: RouteLocationNormalized,
  _from: RouteLocationNormalized,
  next: NavigationGuardNext,
) {
  const token = localStorage.getItem('token')
  const isLoggedIn = !!token

  // 设置页面标题
  if (to.meta.title) {
    document.title = `${to.meta.title} - QX课堂`
  }

  // 需要认证但未登录 -> 跳转登录页
  if (to.matched.some((record) => record.meta.requiresAuth) && !isLoggedIn) {
    next({ name: 'Login', query: { redirect: to.fullPath } })
    return
  }

  // 已登录访问登录 / 注册页 -> 跳转工作台
  if (isLoggedIn && (to.name === 'Login' || to.name === 'Register')) {
    next({ name: 'Dashboard' })
    return
  }

  next()
}
