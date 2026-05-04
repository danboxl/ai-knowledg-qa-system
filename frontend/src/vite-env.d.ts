/**
 * 全局类型声明
 */
import 'vue'

declare module 'vue' {
  interface ComponentCustomProperties {
    $message: any
    $notify: any
    $dialog: any
    $loading: any
  }
}

declare module 'element-plus' {
  interface ElMessage {
    success(message: string): void
    warning(message: string): void
    error(message: string): void
    info(message: string): void
  }
}
