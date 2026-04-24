import type { RouteRecordRaw } from 'vue-router'

/** 需要认证的路由 meta 标记 */
declare module 'vue-router' {
  interface RouteMeta {
    requiresAuth?: boolean
    title?: string
  }
}

import { createRouter, createWebHistory } from 'vue-router'
import DefaultLayout from '@/layouts/DefaultLayout.vue'
import PresentationLayout from '@/layouts/PresentationLayout.vue'
import { authGuard } from './guards/auth'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    redirect: '/dashboard',
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/auth/LoginView.vue'),
    meta: { title: '登录' },
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/auth/RegisterView.vue'),
    meta: { title: '注册' },
  },
  {
    path: '/',
    component: DefaultLayout,
    meta: { requiresAuth: true },
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/DashboardView.vue'),
        meta: { title: '工作台' },
      },
      {
        path: 'rooms',
        name: 'RoomList',
        component: () => import('@/views/room/RoomListView.vue'),
        meta: { title: '教室列表' },
      },
      {
        path: 'rooms/create',
        name: 'RoomCreate',
        component: () => import('@/views/room/RoomCreateView.vue'),
        meta: { title: '创建教室' },
      },
      {
        path: 'rooms/:id',
        name: 'RoomDetail',
        component: () => import('@/views/room/RoomDetailView.vue'),
        meta: { title: '教室详情' },
      },
      {
        path: 'presentations',
        name: 'PresentationList',
        component: () => import('@/views/presentation/PresentationList.vue'),
        meta: { title: '课件库' },
      },
      {
        path: 'presentations/create',
        name: 'PresentationCreate',
        component: () => import('@/views/presentation/PresentationEditor.vue'),
        meta: { title: '创建课件' },
      },
      {
        path: 'presentations/:id/edit',
        name: 'PresentationEdit',
        component: () => import('@/views/presentation/PresentationEditor.vue'),
        meta: { title: '编辑课件' },
      },
    ],
  },
  {
    path: '/presentations/:id/present',
    component: PresentationLayout,
    meta: { requiresAuth: true, title: '演示模式' },
    children: [
      {
        path: '',
        name: 'PresentationMode',
        component: () => import('@/views/presentation/PresentationMode.vue'),
      },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// 全局前置守卫
router.beforeEach(authGuard)

export default router
