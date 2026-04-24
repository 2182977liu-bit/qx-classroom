// ============================================
// 青心·课堂 - Global Type Declarations
// ============================================

/** 任意对象类型 */
export type AnyObject = Record<string, unknown>

/** 可选字段工具类型 */
export type Optional<T, K extends keyof T> = Omit<T, K> & Partial<Pick<T, K>>

/** 必填字段工具类型 */
export type Required<T, K extends keyof T> = T & Required<Pick<T, K>>

/** 深度只读 */
export type DeepReadonly<T> = {
  readonly [P in keyof T]: T[P] extends object ? DeepReadonly<T[P]> : T[P]
}

/** 深度部分 */
export type DeepPartial<T> = {
  [P in keyof T]?: T[P] extends object ? DeepPartial<T[P]> : T[P]
}

/** 提取 Promise 的值类型 */
export type Awaited<T> = T extends Promise<infer U> ? U : T

/** 函数类型 */
export type Fn<T = void> = () => T
export type FnWithArgs<T, A extends unknown[] = []> = (...args: A) => T

/** 键值对类型 */
export type KeyValue<K extends string | number, V> = {
  key: K
  value: V
}

/** 树形节点 */
export interface TreeNode<T = unknown> {
  id: string | number
  label: string
  children?: TreeNode<T>[]
  data?: T
  disabled?: boolean
}

/** 分页组件绑定值 */
export interface Pagination {
  page: number
  pageSize: number
  total: number
}

/** 表格列配置 */
export interface TableColumn {
  prop: string
  label: string
  width?: number | string
  minWidth?: number | string
  fixed?: 'left' | 'right' | boolean
  sortable?: boolean
  align?: 'left' | 'center' | 'right'
  headerAlign?: 'left' | 'center' | 'right'
  slot?: string
  formatter?: (row: AnyObject, column: AnyObject, cellValue: unknown, index: number) => string
}

/** 搜索表单字段 */
export interface SearchField {
  prop: string
  label: string
  type: 'input' | 'select' | 'date' | 'daterange' | 'number'
  placeholder?: string
  options?: { label: string; value: string | number }[]
  defaultValue?: unknown
}

/** 文件上传信息 */
export interface UploadFileInfo {
  uid: string
  name: string
  url?: string
  status: 'ready' | 'uploading' | 'success' | 'error'
  percentage?: number
  raw?: File
  response?: AnyObject
}

/** 菜单项 */
export interface MenuItem {
  path: string
  title: string
  icon?: string
  children?: MenuItem[]
  hidden?: boolean
  meta?: {
    title: string
    icon?: string
    roles?: string[]
    keepAlive?: boolean
  }
}

/** 标签页 */
export interface TabItem {
  path: string
  title: string
  name: string
  icon?: string
  closable?: boolean
}

/** 主题模式 */
export type ThemeMode = 'light' | 'dark'

/** 布局尺寸 */
export type LayoutSize = 'default' | 'large' | 'small'

/** 应用全局状态 */
export interface AppState {
  theme: ThemeMode
  layoutSize: LayoutSize
  sidebarCollapsed: boolean
  locale: 'zh-CN' | 'en'
}
