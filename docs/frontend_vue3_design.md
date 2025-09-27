# 前端Vue3管理系统架构设计文档

## 1. 前端架构概述

### 1.1 技术栈选择
- **Vue 3**: 采用Composition API，提供更好的TypeScript支持
- **TypeScript**: 提供类型安全和更好的开发体验
- **Vite**: 快速的构建工具和开发服务器
- **Vue Router 4**: 路由管理
- **Pinia**: 状态管理（Vue 3推荐）
- **PrimeVue 3**: 企业级Vue UI组件库
- **PrimeFlex**: 响应式CSS工具库
- **PrimeIcons**: 官方图标库
- **Axios**: HTTP客户端
- **Socket.io**: WebSocket通信
- **Chart.js**: 数据可视化（配合PrimeVue Chart组件）

### 1.2 项目结构
```
frontend/
├── public/                     # 静态资源
│   ├── favicon.ico
│   └── index.html
├── src/
│   ├── api/                    # API接口
│   │   ├── auth.ts
│   │   ├── chat.ts
│   │   ├── knowledge.ts
│   │   ├── tenant.ts
│   │   └── user.ts
│   ├── assets/                 # 资源文件
│   │   ├── images/
│   │   ├── icons/
│   │   └── styles/
│   ├── components/             # 通用组件
│   │   ├── common/             # 基础组件
│   │   ├── chat/               # 聊天相关组件
│   │   ├── knowledge/          # 知识库组件
│   │   └── layout/             # 布局组件
│   ├── composables/            # 组合式函数
│   │   ├── useAuth.ts
│   │   ├── useChat.ts
│   │   ├── usePermission.ts
│   │   └── useTenant.ts
│   ├── layouts/                # 页面布局
│   │   ├── AdminLayout.vue
│   │   ├── ChatLayout.vue
│   │   └── AuthLayout.vue
│   ├── pages/                  # 页面组件
│   │   ├── auth/               # 认证页面
│   │   ├── admin/              # 管理页面
│   │   ├── chat/               # 聊天页面
│   │   └── knowledge/          # 知识库页面
│   ├── router/                 # 路由配置
│   │   ├── index.ts
│   │   ├── guards.ts
│   │   └── modules/
│   ├── stores/                 # 状态管理
│   │   ├── auth.ts
│   │   ├── chat.ts
│   │   ├── tenant.ts
│   │   └── user.ts
│   ├── types/                  # 类型定义
│   │   ├── api.ts
│   │   ├── chat.ts
│   │   └── user.ts
│   ├── utils/                  # 工具函数
│   │   ├── request.ts
│   │   ├── storage.ts
│   │   ├── permission.ts
│   │   └── constants.ts
│   ├── App.vue                 # 根组件
│   └── main.ts                 # 入口文件
├── package.json
├── vite.config.ts
├── tsconfig.json
├── tailwind.config.js
└── README.md
```

### 1.3 架构设计图
```
┌─────────────────────────────────────────────────────────────┐
│                    Vue3 前端架构                            │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │   用户界面  │  │  管理界面   │  │  聊天界面   │         │
│  │    (UI)     │  │  (Admin)    │  │   (Chat)    │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │   路由管理  │  │   状态管理  │  │   权限控制  │         │
│  │(Vue Router) │  │   (Pinia)   │  │(Permission) │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │  组件系统   │  │  API管理    │  │  工具函数   │         │
│  │(Components) │  │   (API)     │  │   (Utils)   │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │  HTTP客户端 │  │  WebSocket  │  │  本地存储   │         │
│  │   (Axios)   │  │(Socket.io)  │  │(LocalStorage)│         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
└─────────────────────────────────────────────────────────────┘
                              │
                    ┌─────────────────┐
                    │   后端API服务   │
                    │   (FastAPI)     │
                    └─────────────────┘
```

## 2. 核心配置文件

### 2.1 Vite配置
```typescript
// vite.config.ts
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path'
import AutoImport from 'unplugin-auto-import/vite'
import Components from 'unplugin-vue-components/vite'
import { PrimeVueResolver } from 'unplugin-vue-components/resolvers'

export default defineConfig({
  plugins: [
    vue(),
    AutoImport({
      resolvers: [PrimeVueResolver()],
      imports: ['vue', 'vue-router', 'pinia'],
      dts: true
    }),
    Components({
      resolvers: [PrimeVueResolver()],
      dts: true
    })
  ],
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src'),
      '@/components': resolve(__dirname, 'src/components'),
      '@/api': resolve(__dirname, 'src/api'),
      '@/utils': resolve(__dirname, 'src/utils'),
      '@/stores': resolve(__dirname, 'src/stores'),
      '@/types': resolve(__dirname, 'src/types')
    }
  },
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, '')
      },
      '/ws': {
        target: 'ws://localhost:8000',
        ws: true
      }
    }
  },
  build: {
    outDir: 'dist',
    sourcemap: false,
    rollupOptions: {
      output: {
        manualChunks: {
          'primevue': ['primevue'],
          'vue-vendor': ['vue', 'vue-router', 'pinia'],
          'utils': ['axios', 'dayjs', 'lodash-es']
        }
      }
    }
  }
})
```

### 2.2 TypeScript配置
```json
// tsconfig.json
{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "preserve",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true,
    "baseUrl": ".",
    "paths": {
      "@/*": ["src/*"],
      "@/components/*": ["src/components/*"],
      "@/api/*": ["src/api/*"],
      "@/utils/*": ["src/utils/*"],
      "@/stores/*": ["src/stores/*"],
      "@/types/*": ["src/types/*"]
    }
  },
  "include": ["src/**/*.ts", "src/**/*.d.ts", "src/**/*.tsx", "src/**/*.vue"],
  "references": [{ "path": "./tsconfig.node.json" }]
}
```

### 2.3 PrimeVue主题配置
```typescript
// main.ts
import { createApp } from 'vue'
import PrimeVue from 'primevue/config'
import ToastService from 'primevue/toastservice'
import ConfirmationService from 'primevue/confirmationservice'
import DialogService from 'primevue/dialogservice'
import Tooltip from 'primevue/tooltip'
import BadgeDirective from 'primevue/badgedirective'
import Ripple from 'primevue/ripple'
import StyleClass from 'primevue/styleclass'
import FocusTrap from 'primevue/focustrap'

// PrimeVue样式
import 'primevue/resources/themes/lara-light-blue/theme.css'
import 'primevue/resources/primevue.min.css'
import 'primeicons/primeicons.css'
import 'primeflex/primeflex.css'

// 自定义样式
import '@/assets/styles/main.css'

const app = createApp(App)

app.use(PrimeVue, {
  ripple: true,
  inputStyle: 'outlined',
  locale: {
    startsWith: '开始于',
    contains: '包含',
    notContains: '不包含',
    endsWith: '结束于',
    equals: '等于',
    notEquals: '不等于',
    noFilter: '无过滤器',
    lt: '小于',
    lte: '小于等于',
    gt: '大于',
    gte: '大于等于',
    dateIs: '日期是',
    dateIsNot: '日期不是',
    dateBefore: '日期早于',
    dateAfter: '日期晚于',
    clear: '清除',
    apply: '应用',
    matchAll: '匹配所有',
    matchAny: '匹配任意',
    addRule: '添加规则',
    removeRule: '删除规则',
    accept: '是',
    reject: '否',
    choose: '选择',
    upload: '上传',
    cancel: '取消',
    dayNames: ['星期日', '星期一', '星期二', '星期三', '星期四', '星期五', '星期六'],
    dayNamesShort: ['日', '一', '二', '三', '四', '五', '六'],
    dayNamesMin: ['日', '一', '二', '三', '四', '五', '六'],
    monthNames: ['一月', '二月', '三月', '四月', '五月', '六月', '七月', '八月', '九月', '十月', '十一月', '十二月'],
    monthNamesShort: ['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月', '9月', '10月', '11月', '12月'],
    today: '今天',
    weekHeader: '周'
  }
})

app.use(ToastService)
app.use(ConfirmationService)
app.use(DialogService)

// 指令
app.directive('tooltip', Tooltip)
app.directive('badge', BadgeDirective)
app.directive('ripple', Ripple)
app.directive('styleclass', StyleClass)
app.directive('focustrap', FocusTrap)

app.mount('#app')
```

### 2.4 自定义样式配置
```css
/* assets/styles/main.css */
:root {
  --primary-color: #3B82F6;
  --primary-color-text: #ffffff;
  --surface-0: #ffffff;
  --surface-50: #f8fafc;
  --surface-100: #f1f5f9;
  --surface-200: #e2e8f0;
  --surface-300: #cbd5e1;
  --surface-400: #94a3b8;
  --surface-500: #64748b;
  --surface-600: #475569;
  --surface-700: #334155;
  --surface-800: #1e293b;
  --surface-900: #0f172a;
  --gray-50: #f9fafb;
  --gray-100: #f3f4f6;
  --gray-200: #e5e7eb;
  --gray-300: #d1d5db;
  --gray-400: #9ca3af;
  --gray-500: #6b7280;
  --gray-600: #4b5563;
  --gray-700: #374151;
  --gray-800: #1f2937;
  --gray-900: #111827;
}

/* 自定义组件样式 */
.chat-window {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.messages-container {
  flex: 1;
  overflow-y: auto;
  padding: 1rem;
}

.typing-indicator {
  display: flex;
  align-items: center;
  gap: 0.25rem;
}

.typing-indicator span {
  height: 0.5rem;
  width: 0.5rem;
  background-color: var(--surface-400);
  border-radius: 50%;
  animation: typing 1.4s infinite ease-in-out;
}

.typing-indicator span:nth-child(1) {
  animation-delay: -0.32s;
}

.typing-indicator span:nth-child(2) {
  animation-delay: -0.16s;
}

@keyframes typing {
  0%, 80%, 100% {
    transform: scale(0);
  }
  40% {
    transform: scale(1);
  }
}
```

## 3. 状态管理设计

### 3.1 认证状态管理
```typescript
// stores/auth.ts
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { User, LoginRequest, LoginResponse } from '@/types/auth'
import { authApi } from '@/api/auth'
import { storage } from '@/utils/storage'

export const useAuthStore = defineStore('auth', () => {
  // 状态
  const user = ref<User | null>(null)
  const token = ref<string>('')
  const isLoading = ref(false)
  const permissions = ref<string[]>([])

  // 计算属性
  const isAuthenticated = computed(() => !!token.value && !!user.value)
  const userRole = computed(() => user.value?.role || '')
  const hasPermission = computed(() => {
    return (permission: string) => permissions.value.includes(permission)
  })

  // 方法
  const login = async (credentials: LoginRequest): Promise<boolean> => {
    try {
      isLoading.value = true
      const response = await authApi.login(credentials)
      
      if (response.success) {
        token.value = response.data.token
        user.value = response.data.user
        permissions.value = response.data.permissions
        
        // 保存到本地存储
        storage.setToken(token.value)
        storage.setUser(user.value)
        
        return true
      }
      return false
    } catch (error) {
      console.error('Login failed:', error)
      return false
    } finally {
      isLoading.value = false
    }
  }

  const logout = async (): Promise<void> => {
    try {
      await authApi.logout()
    } catch (error) {
      console.error('Logout failed:', error)
    } finally {
      // 清除状态
      user.value = null
      token.value = ''
      permissions.value = []
      
      // 清除本地存储
      storage.clearAuth()
    }
  }

  const refreshToken = async (): Promise<boolean> => {
    try {
      const response = await authApi.refreshToken()
      if (response.success) {
        token.value = response.data.token
        storage.setToken(token.value)
        return true
      }
      return false
    } catch (error) {
      console.error('Token refresh failed:', error)
      await logout()
      return false
    }
  }

  const initAuth = (): void => {
    const savedToken = storage.getToken()
    const savedUser = storage.getUser()
    
    if (savedToken && savedUser) {
      token.value = savedToken
      user.value = savedUser
    }
  }

  const updateProfile = async (profileData: Partial<User>): Promise<boolean> => {
    try {
      const response = await authApi.updateProfile(profileData)
      if (response.success) {
        user.value = { ...user.value!, ...response.data }
        storage.setUser(user.value)
        return true
      }
      return false
    } catch (error) {
      console.error('Profile update failed:', error)
      return false
    }
  }

  return {
    // 状态
    user: readonly(user),
    token: readonly(token),
    isLoading: readonly(isLoading),
    permissions: readonly(permissions),
    
    // 计算属性
    isAuthenticated,
    userRole,
    hasPermission,
    
    // 方法
    login,
    logout,
    refreshToken,
    initAuth,
    updateProfile
  }
})
```

### 3.2 租户状态管理
```typescript
// stores/tenant.ts
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { Tenant, TenantConfig } from '@/types/tenant'
import { tenantApi } from '@/api/tenant'

export const useTenantStore = defineStore('tenant', () => {
  // 状态
  const currentTenant = ref<Tenant | null>(null)
  const tenantConfig = ref<TenantConfig>({})
  const isLoading = ref(false)
  const tenantList = ref<Tenant[]>([])

  // 计算属性
  const tenantId = computed(() => currentTenant.value?.id || 0)
  const tenantName = computed(() => currentTenant.value?.name || '')
  const tenantFeatures = computed(() => currentTenant.value?.features || {})
  const tenantLimits = computed(() => currentTenant.value?.limits || {})

  // 方法
  const initTenant = async (): Promise<void> => {
    try {
      isLoading.value = true
      
      // 从域名或请求头获取租户信息
      const hostname = window.location.hostname
      const response = await tenantApi.getTenantByDomain(hostname)
      
      if (response.success) {
        currentTenant.value = response.data.tenant
        tenantConfig.value = response.data.config
        
        // 应用租户配置
        applyTenantConfig(tenantConfig.value)
      }
    } catch (error) {
      console.error('Failed to initialize tenant:', error)
    } finally {
      isLoading.value = false
    }
  }

  const switchTenant = async (tenantId: number): Promise<boolean> => {
    try {
      isLoading.value = true
      const response = await tenantApi.getTenant(tenantId)
      
      if (response.success) {
        currentTenant.value = response.data.tenant
        tenantConfig.value = response.data.config
        applyTenantConfig(tenantConfig.value)
        return true
      }
      return false
    } catch (error) {
      console.error('Failed to switch tenant:', error)
      return false
    } finally {
      isLoading.value = false
    }
  }

  const updateTenantConfig = async (config: Partial<TenantConfig>): Promise<boolean> => {
    try {
      const response = await tenantApi.updateConfig(tenantId.value, config)
      if (response.success) {
        tenantConfig.value = { ...tenantConfig.value, ...config }
        applyTenantConfig(tenantConfig.value)
        return true
      }
      return false
    } catch (error) {
      console.error('Failed to update tenant config:', error)
      return false
    }
  }

  const applyTenantConfig = (config: TenantConfig): void => {
    // 应用主题
    if (config.theme) {
      document.documentElement.setAttribute('data-theme', config.theme)
    }
    
    // 应用语言
    if (config.language) {
      document.documentElement.setAttribute('lang', config.language)
    }
    
    // 应用自定义CSS
    if (config.customCss) {
      const styleElement = document.getElementById('tenant-custom-css')
      if (styleElement) {
        styleElement.textContent = config.customCss
      } else {
        const style = document.createElement('style')
        style.id = 'tenant-custom-css'
        style.textContent = config.customCss
        document.head.appendChild(style)
      }
    }
  }

  const hasFeature = (feature: string): boolean => {
    return tenantFeatures.value[feature] === true
  }

  const checkLimit = (limitType: string, currentValue: number): boolean => {
    const limit = tenantLimits.value[limitType]
    return limit ? currentValue < limit : true
  }

  return {
    // 状态
    currentTenant: readonly(currentTenant),
    tenantConfig: readonly(tenantConfig),
    isLoading: readonly(isLoading),
    tenantList: readonly(tenantList),
    
    // 计算属性
    tenantId,
    tenantName,
    tenantFeatures,
    tenantLimits,
    
    // 方法
    initTenant,
    switchTenant,
    updateTenantConfig,
    hasFeature,
    checkLimit
  }
})
```

### 3.3 聊天状态管理
```typescript
// stores/chat.ts
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { ChatSession, Message, SendMessageRequest } from '@/types/chat'
import { chatApi } from '@/api/chat'
import { useSocketStore } from './socket'

export const useChatStore = defineStore('chat', () => {
  // 状态
  const sessions = ref<ChatSession[]>([])
  const currentSession = ref<ChatSession | null>(null)
  const messages = ref<Message[]>([])
  const isLoading = ref(false)
  const isTyping = ref(false)
  const unreadCount = ref(0)

  // 计算属性
  const currentSessionId = computed(() => currentSession.value?.id || '')
  const hasActiveSession = computed(() => !!currentSession.value)
  const sortedMessages = computed(() => 
    [...messages.value].sort((a, b) => 
      new Date(a.timestamp).getTime() - new Date(b.timestamp).getTime()
    )
  )

  // 方法
  const loadSessions = async (): Promise<void> => {
    try {
      isLoading.value = true
      const response = await chatApi.getSessions()
      if (response.success) {
        sessions.value = response.data
      }
    } catch (error) {
      console.error('Failed to load sessions:', error)
    } finally {
      isLoading.value = false
    }
  }

  const createSession = async (userId?: number): Promise<ChatSession | null> => {
    try {
      const response = await chatApi.createSession({ userId })
      if (response.success) {
        const newSession = response.data
        sessions.value.unshift(newSession)
        return newSession
      }
      return null
    } catch (error) {
      console.error('Failed to create session:', error)
      return null
    }
  }

  const selectSession = async (sessionId: string): Promise<void> => {
    try {
      isLoading.value = true
      
      // 查找会话
      const session = sessions.value.find(s => s.id === sessionId)
      if (!session) return
      
      currentSession.value = session
      
      // 加载消息历史
      const response = await chatApi.getMessages(sessionId)
      if (response.success) {
        messages.value = response.data
      }
      
      // 标记为已读
      if (session.unreadCount > 0) {
        await markAsRead(sessionId)
      }
    } catch (error) {
      console.error('Failed to select session:', error)
    } finally {
      isLoading.value = false
    }
  }

  const sendMessage = async (content: string, type: string = 'text'): Promise<boolean> => {
    if (!currentSession.value) return false

    try {
      const messageData: SendMessageRequest = {
        sessionId: currentSession.value.id,
        content,
        type
      }

      // 添加用户消息到本地
      const userMessage: Message = {
        id: Date.now().toString(),
        sessionId: currentSession.value.id,
        content,
        type,
        sender: 'user',
        timestamp: new Date().toISOString(),
        status: 'sending'
      }
      messages.value.push(userMessage)

      // 发送消息
      const response = await chatApi.sendMessage(messageData)
      
      if (response.success) {
        // 更新消息状态
        const index = messages.value.findIndex(m => m.id === userMessage.id)
        if (index !== -1) {
          messages.value[index] = { ...userMessage, ...response.data.userMessage }
        }
        
        // 添加AI回复
        if (response.data.aiMessage) {
          messages.value.push(response.data.aiMessage)
        }
        
        // 更新会话信息
        updateSessionLastMessage(currentSession.value.id, response.data.aiMessage || userMessage)
        
        return true
      } else {
        // 标记消息发送失败
        const index = messages.value.findIndex(m => m.id === userMessage.id)
        if (index !== -1) {
          messages.value[index].status = 'failed'
        }
        return false
      }
    } catch (error) {
      console.error('Failed to send message:', error)
      return false
    }
  }

  const retryMessage = async (messageId: string): Promise<boolean> => {
    const message = messages.value.find(m => m.id === messageId)
    if (!message || message.status !== 'failed') return false

    message.status = 'sending'
    return await sendMessage(message.content, message.type)
  }

  const deleteMessage = async (messageId: string): Promise<boolean> => {
    try {
      const response = await chatApi.deleteMessage(messageId)
      if (response.success) {
        const index = messages.value.findIndex(m => m.id === messageId)
        if (index !== -1) {
          messages.value.splice(index, 1)
        }
        return true
      }
      return false
    } catch (error) {
      console.error('Failed to delete message:', error)
      return false
    }
  }

  const markAsRead = async (sessionId: string): Promise<void> => {
    try {
      await chatApi.markAsRead(sessionId)
      
      // 更新本地状态
      const session = sessions.value.find(s => s.id === sessionId)
      if (session) {
        unreadCount.value -= session.unreadCount
        session.unreadCount = 0
      }
    } catch (error) {
      console.error('Failed to mark as read:', error)
    }
  }

  const updateSessionLastMessage = (sessionId: string, message: Message): void => {
    const session = sessions.value.find(s => s.id === sessionId)
    if (session) {
      session.lastMessage = message
      session.updatedAt = message.timestamp
      
      // 移动到顶部
      const index = sessions.value.indexOf(session)
      if (index > 0) {
        sessions.value.splice(index, 1)
        sessions.value.unshift(session)
      }
    }
  }

  const clearCurrentSession = (): void => {
    currentSession.value = null
    messages.value = []
  }

  // WebSocket事件处理
  const socketStore = useSocketStore()
  
  const handleNewMessage = (message: Message): void => {
    if (currentSession.value && message.sessionId === currentSession.value.id) {
      messages.value.push(message)
    }
    
    updateSessionLastMessage(message.sessionId, message)
    
    // 更新未读计数
    if (message.sender !== 'user') {
      const session = sessions.value.find(s => s.id === message.sessionId)
      if (session && (!currentSession.value || currentSession.value.id !== session.id)) {
        session.unreadCount = (session.unreadCount || 0) + 1
        unreadCount.value += 1
      }
    }
  }

  const handleTypingStatus = (data: { sessionId: string; isTyping: boolean }): void => {
    if (currentSession.value && data.sessionId === currentSession.value.id) {
      isTyping.value = data.isTyping
    }
  }

  // 初始化WebSocket监听
  const initSocketListeners = (): void => {
    socketStore.on('new_message', handleNewMessage)
    socketStore.on('typing_status', handleTypingStatus)
  }

  return {
    // 状态
    sessions: readonly(sessions),
    currentSession: readonly(currentSession),
    messages: readonly(messages),
    isLoading: readonly(isLoading),
    isTyping: readonly(isTyping),
    unreadCount: readonly(unreadCount),
    
    // 计算属性
    currentSessionId,
    hasActiveSession,
    sortedMessages,
    
    // 方法
    loadSessions,
    createSession,
    selectSession,
    sendMessage,
    retryMessage,
    deleteMessage,
    markAsRead,
    clearCurrentSession,
    initSocketListeners
  }
})
```

## 4. 路由设计

### 4.1 路由配置
```typescript
// router/index.ts
import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'
import { setupRouterGuards } from './guards'

// 布局组件
import AdminLayout from '@/layouts/AdminLayout.vue'
import ChatLayout from '@/layouts/ChatLayout.vue'
import AuthLayout from '@/layouts/AuthLayout.vue'

// 路由模块
import authRoutes from './modules/auth'
import adminRoutes from './modules/admin'
import chatRoutes from './modules/chat'
import knowledgeRoutes from './modules/knowledge'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    redirect: '/chat'
  },
  {
    path: '/auth',
    component: AuthLayout,
    children: authRoutes
  },
  {
    path: '/admin',
    component: AdminLayout,
    meta: { requiresAuth: true, requiresRole: 'admin' },
    children: adminRoutes
  },
  {
    path: '/chat',
    component: ChatLayout,
    meta: { requiresAuth: true },
    children: chatRoutes
  },
  {
    path: '/knowledge',
    component: AdminLayout,
    meta: { requiresAuth: true, requiresPermission: 'knowledge.view' },
    children: knowledgeRoutes
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/pages/error/NotFound.vue')
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) {
      return savedPosition
    } else {
      return { top: 0 }
    }
  }
})

// 设置路由守卫
setupRouterGuards(router)

export default router
```

### 4.2 路由守卫
```typescript
// router/guards.ts
import type { Router } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useTenantStore } from '@/stores/tenant'
import { useToast } from 'primevue/usetoast'

export function setupRouterGuards(router: Router) {
  // 全局前置守卫
  router.beforeEach(async (to, from, next) => {
    const authStore = useAuthStore()
    const tenantStore = useTenantStore()
    const toast = useToast()
    
    // 初始化租户信息
    if (!tenantStore.currentTenant) {
      await tenantStore.initTenant()
    }
    
    // 检查认证
    if (to.meta.requiresAuth && !authStore.isAuthenticated) {
      toast.add({
        severity: 'warn',
        summary: '提示',
        detail: '请先登录',
        life: 3000
      })
      next({ path: '/auth/login', query: { redirect: to.fullPath } })
      return
    }
    
    // 检查角色权限
    if (to.meta.requiresRole) {
      const requiredRole = to.meta.requiresRole as string
      if (authStore.userRole !== requiredRole) {
        toast.add({
          severity: 'error',
          summary: '错误',
          detail: '权限不足',
          life: 3000
        })
        next('/403')
        return
      }
    }
    
    // 检查具体权限
    if (to.meta.requiresPermission) {
      const requiredPermission = to.meta.requiresPermission as string
      if (!authStore.hasPermission(requiredPermission)) {
        toast.add({
          severity: 'error',
          summary: '错误',
          detail: '权限不足',
          life: 3000
        })
        next('/403')
        return
      }
    }
    
    // 检查租户功能权限
    if (to.meta.requiresFeature) {
      const requiredFeature = to.meta.requiresFeature as string
      if (!tenantStore.hasFeature(requiredFeature)) {
        toast.add({
          severity: 'error',
          summary: '错误',
          detail: '当前套餐不支持此功能',
          life: 3000
        })
        next('/upgrade')
        return
      }
    }
    
    next()
  })
  
  // 全局后置钩子
  router.afterEach((to) => {
    // 设置页面标题
    const tenantStore = useTenantStore()
    const baseTitle = tenantStore.tenantName || 'ChatBot'
    document.title = to.meta.title ? `${to.meta.title} - ${baseTitle}` : baseTitle
    
    // 埋点统计
    if (typeof gtag !== 'undefined') {
      gtag('config', 'GA_MEASUREMENT_ID', {
        page_title: document.title,
        page_location: window.location.href
      })
    }
  })
}
```

### 4.3 路由模块
```typescript
// router/modules/admin.ts
import type { RouteRecordRaw } from 'vue-router'

const adminRoutes: RouteRecordRaw[] = [
  {
    path: '',
    redirect: '/admin/dashboard'
  },
  {
    path: 'dashboard',
    name: 'AdminDashboard',
    component: () => import('@/pages/admin/Dashboard.vue'),
    meta: {
      title: '仪表板',
      icon: 'dashboard'
    }
  },
  {
    path: 'users',
    name: 'UserManagement',
    component: () => import('@/pages/admin/UserManagement.vue'),
    meta: {
      title: '用户管理',
      icon: 'users',
      requiresPermission: 'user.view'
    }
  },
  {
    path: 'sessions',
    name: 'SessionManagement',
    component: () => import('@/pages/admin/SessionManagement.vue'),
    meta: {
      title: '会话管理',
      icon: 'chat',
      requiresPermission: 'session.view'
    }
  },
  {
    path: 'knowledge',
    name: 'KnowledgeManagement',
    component: () => import('@/pages/admin/KnowledgeManagement.vue'),
    meta: {
      title: '知识库管理',
      icon: 'book',
      requiresPermission: 'knowledge.manage'
    }
  },
  {
    path: 'analytics',
    name: 'Analytics',
    component: () => import('@/pages/admin/Analytics.vue'),
    meta: {
      title: '数据分析',
      icon: 'chart',
      requiresPermission: 'analytics.view'
    }
  },
  {
    path: 'settings',
    name: 'Settings',
    component: () => import('@/pages/admin/Settings.vue'),
    meta: {
      title: '系统设置',
      icon: 'settings',
      requiresPermission: 'settings.manage'
    }
  }
]

export default adminRoutes
```

## 5. 核心组件设计

### 5.1 聊天组件
```vue
<!-- components/chat/ChatWindow.vue -->
<template>
  <div class="chat-window">
    <!-- 聊天头部 -->
    <div class="chat-header flex align-items-center justify-content-between p-4 border-bottom-1 surface-border">
      <div class="flex align-items-center gap-3">
        <Avatar 
          :image="currentSession?.avatar" 
          :label="currentSession?.name?.charAt(0)"
          size="large" 
          shape="circle"
        />
        <div>
          <h3 class="m-0 font-medium text-900">{{ currentSession?.name || '新对话' }}</h3>
          <p class="m-0 text-sm text-600">
            {{ currentSession?.status === 'online' ? '在线' : '离线' }}
          </p>
        </div>
      </div>
      
      <div class="flex align-items-center gap-2">
        <Button 
          v-if="hasFeature('human_transfer')"
          label="转人工"
          icon="pi pi-user"
          size="small"
          @click="requestHumanTransfer"
        />
        <Menu ref="menu" :model="menuItems" :popup="true" />
        <Button 
          icon="pi pi-ellipsis-v" 
          text 
          size="small"
          @click="toggleMenu"
        />
      </div>
    </div>
    
    <!-- 消息列表 -->
    <div 
      ref="messagesContainer"
      class="messages-container flex-1 overflow-y-auto p-4"
      @scroll="handleScroll"
    >
      <div v-if="isLoading" class="text-center py-4">
        <ProgressSpinner style="width: 30px; height: 30px" strokeWidth="4" />
        <span class="ml-2 text-600">加载中...</span>
      </div>
      
      <ChatMessage
        v-for="message in sortedMessages"
        :key="message.id"
        :message="message"
        @retry="retryMessage"
        @delete="deleteMessage"
        class="mb-3"
      />
      
      <div v-if="isTyping" class="flex align-items-center gap-2 text-600">
        <div class="typing-indicator">
          <span></span>
          <span></span>
          <span></span>
        </div>
        <span class="text-sm">AI正在输入...</span>
      </div>
    </div>
    
    <!-- 输入区域 -->
    <div class="chat-input border-top-1 surface-border p-4">
      <ChatInput
        v-model="inputMessage"
        :disabled="!hasActiveSession || isLoading"
        :placeholder="inputPlaceholder"
        @send="handleSendMessage"
        @file-upload="handleFileUpload"
      />
      
      <!-- 快捷回复 -->
      <div v-if="suggestedReplies.length > 0" class="mt-2 flex flex-wrap gap-2">
        <Chip
          v-for="reply in suggestedReplies"
          :key="reply"
          :label="reply"
          class="cursor-pointer"
          @click="selectSuggestedReply(reply)"
        />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, nextTick, watch } from 'vue'
import { useChatStore } from '@/stores/chat'
import { useTenantStore } from '@/stores/tenant'
import { useToast } from 'primevue/usetoast'
import { useConfirm } from 'primevue/useconfirm'
import ChatMessage from './ChatMessage.vue'
import ChatInput from './ChatInput.vue'
import Avatar from 'primevue/avatar'
import Button from 'primevue/button'
import Menu from 'primevue/menu'
import ProgressSpinner from 'primevue/progressspinner'
import Chip from 'primevue/chip'

const chatStore = useChatStore()
const tenantStore = useTenantStore()
const toast = useToast()
const confirm = useConfirm()

// 响应式数据
const messagesContainer = ref<HTMLElement>()
const inputMessage = ref('')
const suggestedReplies = ref<string[]>([])
const menu = ref()

// 菜单项
const menuItems = ref([
  {
    label: '导出对话',
    icon: 'pi pi-download',
    command: () => exportChat()
  },
  {
    label: '清空对话',
    icon: 'pi pi-trash',
    command: () => clearChat()
  },
  {
    separator: true
  },
  {
    label: '结束会话',
    icon: 'pi pi-times',
    command: () => endSession()
  }
])

// 计算属性
const currentSession = computed(() => chatStore.currentSession)
const sortedMessages = computed(() => chatStore.sortedMessages)
const isLoading = computed(() => chatStore.isLoading)
const isTyping = computed(() => chatStore.isTyping)
const hasActiveSession = computed(() => chatStore.hasActiveSession)

const hasFeature = (feature: string) => tenantStore.hasFeature(feature)

const inputPlaceholder = computed(() => {
  if (!hasActiveSession.value) return '请先选择或创建会话'
  if (isLoading.value) return '请稍候...'
  return '输入消息...'
})

// 方法
const toggleMenu = (event: Event) => {
  menu.value.toggle(event)
}

const handleSendMessage = async (content: string, type: string = 'text') => {
  if (!content.trim()) return
  
  const success = await chatStore.sendMessage(content, type)
  if (success) {
    inputMessage.value = ''
    scrollToBottom()
    loadSuggestedReplies()
  } else {
    toast.add({
      severity: 'error',
      summary: '错误',
      detail: '消息发送失败',
      life: 3000
    })
  }
}

const handleFileUpload = async (file: File) => {
  // 处理文件上传
  const formData = new FormData()
  formData.append('file', file)
  
  try {
    // 上传文件并发送消息
    const uploadResponse = await uploadFile(formData)
    if (uploadResponse.success) {
      await handleSendMessage(uploadResponse.data.url, 'file')
    }
  } catch (error) {
    toast.add({
      severity: 'error',
      summary: '错误',
      detail: '文件上传失败',
      life: 3000
    })
  }
}

const retryMessage = async (messageId: string) => {
  const success = await chatStore.retryMessage(messageId)
  if (!success) {
    toast.add({
      severity: 'error',
      summary: '错误',
      detail: '消息重发失败',
      life: 3000
    })
  }
}

const deleteMessage = async (messageId: string) => {
  confirm.require({
    message: '确定要删除这条消息吗？',
    header: '确认删除',
    icon: 'pi pi-exclamation-triangle',
    accept: async () => {
      const success = await chatStore.deleteMessage(messageId)
      if (success) {
        toast.add({
          severity: 'success',
          summary: '成功',
          detail: '消息已删除',
          life: 3000
        })
      } else {
        toast.add({
          severity: 'error',
          summary: '错误',
          detail: '删除失败',
          life: 3000
        })
      }
    }
  })
}

const selectSuggestedReply = (reply: string) => {
  inputMessage.value = reply
}

const requestHumanTransfer = async () => {
  confirm.require({
    message: '确定要转接人工客服吗？',
    header: '转接确认',
    icon: 'pi pi-question-circle',
    accept: async () => {
    
      // 发送转接请求
      await handleSendMessage('请转接人工客服', 'transfer_request')
    }
  })
}

const exportChat = () => {
  // 导出对话记录
  const messages = sortedMessages.value
  const content = messages.map(msg => 
    `${msg.sender === 'user' ? '用户' : 'AI'}: ${msg.content}`
  ).join('\n')
  
  const blob = new Blob([content], { type: 'text/plain' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `chat-${currentSession.value?.id}-${Date.now()}.txt`
  a.click()
  URL.revokeObjectURL(url)
}

const clearChat = async () => {
  confirm.require({
    message: '确定要清空当前对话吗？',
    header: '确认清空',
    icon: 'pi pi-exclamation-triangle',
    accept: async () => {
      // 清空对话逻辑
      toast.add({
        severity: 'success',
        summary: '成功',
        detail: '对话已清空',
        life: 3000
      })
    }
  })
}

const endSession = async () => {
  confirm.require({
    message: '确定要结束当前会话吗？',
    header: '确认结束',
    icon: 'pi pi-exclamation-triangle',
    accept: async () => {
      chatStore.clearCurrentSession()
      toast.add({
        severity: 'success',
        summary: '成功',
        detail: '会话已结束',
        life: 3000
      })
    }
  })
}

const scrollToBottom = () => {
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
    }
  })
}

const handleScroll = () => {
  // 处理滚动事件，实现消息懒加载
  if (messagesContainer.value) {
    const { scrollTop } = messagesContainer.value
    if (scrollTop === 0) {
      // 加载更多历史消息
      loadMoreMessages()
    }
  }
}

const loadMoreMessages = async () => {
  // 加载更多消息逻辑
}

const loadSuggestedReplies = async () => {
  // 加载建议回复
  try {
    const replies = await chatStore.getSuggestedReplies()
    suggestedReplies.value = replies
  } catch (error) {
    console.error('Failed to load suggested replies:', error)
  }
}

// 监听消息变化，自动滚动到底部
watch(
  () => sortedMessages.value.length,
  () => {
    scrollToBottom()
  }
)

// 监听会话变化
watch(
  () => currentSession.value,
  () => {
    if (currentSession.value) {
      loadSuggestedReplies()
    }
  },
  { immediate: true }
)
</script>

<style scoped>
.chat-window {
  height: 100%;
  background: #fff;
}

.messages-container {
  scroll-behavior: smooth;
}

.typing-indicator {
  display: flex;
  align-items: center;
  space-x: 2px;
}

.typing-indicator span {
  height: 8px;
  width: 8px;
  border-radius: 50%;
  background-color: #9ca3af;
  animation: typing 1.4s infinite ease-in-out;
}

.typing-indicator span:nth-child(1) {
  animation-delay: -0.32s;
}

.typing-indicator span:nth-child(2) {
  animation-delay: -0.16s;
}

@keyframes typing {
  0%, 80%, 100% {
    transform: scale(0);
  }
  40% {
    transform: scale(1);
  }
}
</style>
```

### 5.2 知识库管理组件
```vue
<!-- components/knowledge/KnowledgeManager.vue -->
<template>
  <div class="knowledge-manager">
    <!-- 工具栏 -->
    <div class="toolbar flex align-items-center justify-content-between mb-6">
      <div class="flex align-items-center gap-4">
        <InputText
          v-model="searchQuery"
          placeholder="搜索知识库文档..."
          class="w-20rem"
          @input="handleSearch"
        >
          <template #prefix>
            <i class="pi pi-search"></i>
          </template>
        </InputText>
        
        <Dropdown 
          v-model="selectedCategory" 
          :options="categories" 
          option-label="name" 
          option-value="id" 
          placeholder="选择分类" 
          show-clear
        />
      </div>
      
      <div class="flex align-items-center gap-2">
        <Button 
          label="上传文档" 
          icon="pi pi-upload" 
          @click="showUploadDialog = true"
        />
        <Button 
          label="新建文档" 
          icon="pi pi-plus" 
          severity="secondary" 
          @click="showCreateDialog = true"
        />
      </div>
    </div>
    
    <!-- 文档列表 -->
    <DataTable
      v-model:selection="selectedDocuments"
      :value="filteredDocuments"
      :loading="isLoading"
      striped-rows
      selection-mode="multiple"
      data-key="id"
      @selection-change="handleSelectionChange"
    >
      <Column selection-mode="multiple" header-style="width: 3rem"></Column>
      
      <Column field="title" header="标题" style="min-width: 200px">
        <template #body="{ data }">
          <div class="flex align-items-center gap-2">
            <i class="pi pi-file"></i>
            <span class="font-medium">{{ data.title }}</span>
            <Tag v-if="data.status === 'processing'" severity="warning" value="处理中" />
          </div>
        </template>
      </Column>
      
      <Column field="category" header="分类" style="width: 120px">
        <template #body="{ data }">
          <Tag :value="getCategoryName(data.categoryId)" />
        </template>
      </Column>
      
      <Column field="fileSize" header="大小" style="width: 100px">
        <template #body="{ data }">
          {{ formatFileSize(data.fileSize) }}
        </template>
      </Column>
      
      <Column field="createdAt" header="创建时间" style="width: 180px">
        <template #body="{ data }">
          {{ formatDate(data.createdAt) }}
        </template>
      </Column>
      
      <Column header="操作" style="width: 200px">
        <template #body="{ data }">
          <div class="flex gap-2">
            <Button 
              icon="pi pi-eye" 
              size="small" 
              text 
              @click="viewDocument(data)"
              v-tooltip="'查看'"
            />
            <Button 
              icon="pi pi-pencil" 
              size="small" 
              text 
              @click="editDocument(data)"
              v-tooltip="'编辑'"
            />
            <Button 
              icon="pi pi-play" 
              size="small" 
              text 
              @click="testDocument(data)"
              v-tooltip="'测试'"
            />
            <Button 
              icon="pi pi-trash" 
              size="small" 
              text 
              severity="danger" 
              @click="deleteDocument(data)"
              v-tooltip="'删除'"
            />
          </div>
        </template>
      </Column>
    </DataTable>
    
    <!-- 分页 -->
    <div class="pagination mt-6 flex justify-content-center">
      <Paginator
        v-model:first="first"
        :rows="pageSize"
        :total-records="totalCount"
        :rows-per-page-options="[10, 20, 50, 100]"
        template="FirstPageLink PrevPageLink PageLinks NextPageLink LastPageLink RowsPerPageDropdown"
        @page="handlePageChange"
      />
    </div>
    
    <!-- 上传对话框 -->
    <DocumentUploadDialog
      v-model="showUploadDialog"
      @uploaded="handleDocumentUploaded"
    />
    
    <!-- 创建文档对话框 -->
    <DocumentCreateDialog
      v-model="showCreateDialog"
      @created="handleDocumentCreated"
    />
    
    <!-- 文档查看对话框 -->
    <DocumentViewDialog
      v-model="showViewDialog"
      :document="selectedDocument"
    />
    
    <!-- 文档编辑对话框 -->
    <DocumentEditDialog
      v-model="showEditDialog"
      :document="selectedDocument"
      @updated="handleDocumentUpdated"
    />
    
    <!-- 测试对话框 -->
    <DocumentTestDialog
      v-model="showTestDialog"
      :document="selectedDocument"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useToast, useConfirm } from 'primevue/usetoast'
import InputText from 'primevue/inputtext'
import Dropdown from 'primevue/dropdown'
import Button from 'primevue/button'
import DataTable from 'primevue/datatable'
import Column from 'primevue/column'
import Tag from 'primevue/tag'
import Paginator from 'primevue/paginator'
import type { KnowledgeDocument, Category } from '@/types/knowledge'
import { knowledgeApi } from '@/api/knowledge'
import { formatFileSize, formatDate } from '@/utils/format'

// 组件引入
import DocumentUploadDialog from './DocumentUploadDialog.vue'
import DocumentCreateDialog from './DocumentCreateDialog.vue'
import DocumentViewDialog from './DocumentViewDialog.vue'
import DocumentEditDialog from './DocumentEditDialog.vue'
import DocumentTestDialog from './DocumentTestDialog.vue'

// PrimeVue服务
const toast = useToast()
const confirm = useConfirm()

// 响应式数据
const documents = ref<KnowledgeDocument[]>([])
const categories = ref<Category[]>([])
const selectedDocuments = ref<KnowledgeDocument[]>([])
const selectedDocument = ref<KnowledgeDocument | null>(null)

const searchQuery = ref('')
const selectedCategory = ref<number | null>(null)
const currentPage = ref(1)
const pageSize = ref(20)
const totalCount = ref(0)
const first = ref(0)
const isLoading = ref(false)

// 对话框状态
const showUploadDialog = ref(false)
const showCreateDialog = ref(false)
const showViewDialog = ref(false)
const showEditDialog = ref(false)
const showTestDialog = ref(false)

// 计算属性
const filteredDocuments = computed(() => {
  let filtered = documents.value
  
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    filtered = filtered.filter(doc => 
      doc.title.toLowerCase().includes(query) ||
      doc.content.toLowerCase().includes(query)
    )
  }
  
  if (selectedCategory.value) {
    filtered = filtered.filter(doc => doc.categoryId === selectedCategory.value)
  }
  
  return filtered
})

// 方法
const loadDocuments = async () => {
  try {
    isLoading.value = true
    const response = await knowledgeApi.getDocuments({
      page: currentPage.value,
      pageSize: pageSize.value,
      search: searchQuery.value,
      categoryId: selectedCategory.value
    })
    
    if (response.success) {
      documents.value = response.data.items
      totalCount.value = response.data.total
    }
  } catch (error) {
    toast.add({
      severity: 'error',
      summary: '错误',
      detail: '加载文档失败',
      life: 3000
    })
  } finally {
    isLoading.value = false
  }
}

const loadCategories = async () => {
  try {
    const response = await knowledgeApi.getCategories()
    if (response.success) {
      categories.value = response.data
    }
  } catch (error) {
    console.error('Failed to load categories:', error)
  }
}

const getCategoryName = (categoryId: number): string => {
  const category = categories.value.find(c => c.id === categoryId)
  return category?.name || '未分类'
}

const handleSearch = debounce(() => {
  currentPage.value = 1
  first.value = 0
  loadDocuments()
}, 300)

const handleSelectionChange = (selection: KnowledgeDocument[]) => {
  selectedDocuments.value = selection
}

const handlePageChange = (event: any) => {
  first.value = event.first
  pageSize.value = event.rows
  currentPage.value = Math.floor(event.first / event.rows) + 1
  loadDocuments()
}

const viewDocument = (document: KnowledgeDocument) => {
  selectedDocument.value = document
  showViewDialog.value = true
}

const editDocument = (document: KnowledgeDocument) => {
  selectedDocument.value = document
  showEditDialog.value = true
}

const testDocument = (document: KnowledgeDocument) => {
  selectedDocument.value = document
  showTestDialog.value = true
}

const deleteDocument = async (document: KnowledgeDocument) => {
  confirm.require({
    message: `确定要删除文档 "${document.title}" 吗？`,
    header: '确认删除',
    icon: 'pi pi-exclamation-triangle',
    accept: async () => {
      try {
        const response = await knowledgeApi.deleteDocument(document.id)
        if (response.success) {
          toast.add({
            severity: 'success',
            summary: '成功',
            detail: '文档已删除',
            life: 3000
          })
          loadDocuments()
        } else {
          toast.add({
            severity: 'error',
            summary: '错误',
            detail: '删除失败',
            life: 3000
          })
        }
      } catch (error) {
        toast.add({
          severity: 'error',
          summary: '错误',
          detail: '删除失败',
          life: 3000
        })
      }
    }
  })
}

const handleDocumentUploaded = () => {
  loadDocuments()
  toast.add({
    severity: 'success',
    summary: '成功',
    detail: '文档上传成功',
    life: 3000
  })
}

const handleDocumentCreated = () => {
  loadDocuments()
  toast.add({
    severity: 'success',
    summary: '成功',
    detail: '文档创建成功',
    life: 3000
  })
}

const handleDocumentUpdated = () => {
  loadDocuments()
  toast.add({
    severity: 'success',
    summary: '成功',
    detail: '文档更新成功',
    life: 3000
  })
}

// 防抖函数
function debounce(func: Function, wait: number) {
  let timeout: NodeJS.Timeout
  return function executedFunction(...args: any[]) {
    const later = () => {
      clearTimeout(timeout)
      func(...args)
    }
    clearTimeout(timeout)
    timeout = setTimeout(later, wait)
  }
}

// 生命周期
onMounted(() => {
  loadDocuments()
  loadCategories()
})
</script>

<style scoped>
.knowledge-manager {
  padding: 24px;
}

.toolbar {
  background: #f8f9fa;
  padding: 16px;
  border-radius: 8px;
  margin-bottom: 24px;
}
</style>
```

## 6. API接口设计

### 6.1 HTTP客户端配置
```typescript
// utils/request.ts
import axios from 'axios'
import type { AxiosInstance, AxiosRequestConfig, AxiosResponse } from 'axios'
import { useAuthStore } from '@/stores/auth'
import { useTenantStore } from '@/stores/tenant'
import { useToast } from 'primevue/usetoast'
import router from '@/router'

// Toast服务实例
const toast = useToast()

// 创建axios实例
const request: AxiosInstance = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器
request.interceptors.request.use(
  (config: AxiosRequestConfig) => {
    const authStore = useAuthStore()
    const tenantStore = useTenantStore()
    
    // 添加认证token
    if (authStore.token) {
      config.headers = {
        ...config.headers,
        Authorization: `Bearer ${authStore.token}`
      }
    }
    
    // 添加租户ID
    if (tenantStore.tenantId) {
      config.headers = {
        ...config.headers,
        'X-Tenant-ID': tenantStore.tenantId.toString()
      }
    }
    
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器
request.interceptors.response.use(
  (response: AxiosResponse) => {
    const { data } = response
    
    // 统一处理响应格式
    if (data.code !== undefined) {
      if (data.code === 200) {
        return {
          success: true,
          data: data.data,
          message: data.message
        }
      } else {
        toast.add({
          severity: 'error',
          summary: '错误',
          detail: data.message || '请求失败',
          life: 3000
        })
        return {
          success: false,
          data: null,
          message: data.message
        }
      }
    }
    
    return {
      success: true,
      data: data,
      message: 'success'
    }
  },
  async (error) => {
    const { response } = error
    
    if (response) {
      const { status, data } = response
      
      switch (status) {
        case 401:
          // 未授权，清除token并跳转登录
          const authStore = useAuthStore()
          await authStore.logout()
          router.push('/auth/login')
          toast.add({
            severity: 'error',
            summary: '认证失败',
            detail: '登录已过期，请重新登录',
            life: 3000
          })
          break
          
        case 403:
          toast.add({
            severity: 'error',
            summary: '权限错误',
            detail: '权限不足',
            life: 3000
          })
          break
          
        case 404:
          toast.add({
            severity: 'error',
            summary: '资源错误',
            detail: '请求的资源不存在',
            life: 3000
          })
          break
          
        case 429:
          toast.add({
            severity: 'warn',
            summary: '请求限制',
            detail: '请求过于频繁，请稍后再试',
            life: 3000
          })
          break
          
        case 500:
          toast.add({
            severity: 'error',
            summary: '服务器错误',
            detail: '服务器内部错误',
            life: 3000
          })
          break
          
        default:
          toast.add({
            severity: 'error',
            summary: '请求失败',
            detail: data?.message || '请求失败',
            life: 3000
          })
      }
    } else {
      toast.add({
        severity: 'error',
        summary: '网络错误',
        detail: '网络连接失败',
        life: 3000
      })
    }
    
    return Promise.reject(error)
  }
)

export default request
```

### 6.2 API模块
```typescript
// api/chat.ts
import request from '@/utils/request'
import type { 
  ChatSession, 
  Message, 
  SendMessageRequest,
  CreateSessionRequest 
} from '@/types/chat'

export const chatApi = {
  // 获取会话列表
  getSessions: () => {
    return request.get<ChatSession[]>('/chat/sessions')
  },
  
  // 创建会话
  createSession: (data: CreateSessionRequest) => {
    return request.post<ChatSession>('/chat/sessions', data)
  },
  
  // 获取会话详情
  getSession: (sessionId: string) => {
    return request.get<ChatSession>(`/chat/sessions/${sessionId}`)
  },
  
  // 获取消息列表
  getMessages: (sessionId: string, params?: { page?: number; limit?: number }) => {
    return request.get<Message[]>(`/chat/sessions/${sessionId}/messages`, { params })
  },
  
  // 发送消息
  sendMessage: (data: SendMessageRequest) => {
    return request.post<{ userMessage: Message; aiMessage?: Message }>('/chat/messages', data)
  },
  
  // 删除消息
  deleteMessage: (messageId: string) => {
    return request.delete(`/chat/messages/${messageId}`)
  },
  
  // 标记已读
  markAsRead: (sessionId: string) => {
    return request.post(`/chat/sessions/${sessionId}/read`)
  },
  
  // 获取建议回复
  getSuggestedReplies: (sessionId: string) => {
    return request.get<string[]>(`/chat/sessions/${sessionId}/suggestions`)
  },
  
  // 请求人工转接
  requestHumanTransfer: (sessionId: string, reason?: string) => {
    return request.post(`/chat/sessions/${sessionId}/transfer`, { reason })
  }
}
```

## 7. 多租户前端实现

### 7.1 租户主题系统
```typescript
// composables/useTheme.ts
import { ref, computed, watch } from 'vue'
import { useTenantStore } from '@/stores/tenant'

interface ThemeConfig {
  primaryColor: string
  secondaryColor: string
  backgroundColor: string
  textColor: string
  borderColor: string
  fontFamily: string
  borderRadius: string
}

const defaultTheme: ThemeConfig = {
  primaryColor: '#409eff',
  secondaryColor: '#67c23a',
  backgroundColor: '#ffffff',
  textColor: '#303133',
  borderColor: '#dcdfe6',
  fontFamily: 'Inter, system-ui, sans-serif',
  borderRadius: '4px'
}

export function useTheme() {
  const tenantStore = useTenantStore()
  
  const currentTheme = ref<ThemeConfig>(defaultTheme)
  
  const themeVars = computed(() => {
    return {
      '--p-primary-color': currentTheme.value.primaryColor,
      '--p-primary-contrast-color': '#ffffff',
      '--p-surface-0': currentTheme.value.backgroundColor,
      '--p-text-color': currentTheme.value.textColor,
      '--p-border-color': currentTheme.value.borderColor,
      '--p-font-family': currentTheme.value.fontFamily,
      '--p-border-radius': currentTheme.value.borderRadius,
      '--p-success-color': currentTheme.value.secondaryColor
    }
  })
  
  const applyTheme = (theme: Partial<ThemeConfig>) => {
    currentTheme.value = { ...currentTheme.value, ...theme }
    
    // 应用CSS变量
    const root = document.documentElement
    Object.entries(themeVars.value).forEach(([key, value]) => {
      root.style.setProperty(key, value)
    })
  }
  
  const loadTenantTheme = () => {
    const tenantConfig = tenantStore.tenantConfig
    if (tenantConfig.theme) {
      applyTheme(tenantConfig.theme)
    }
  }
  
  // 监听租户配置变化
  watch(
    () => tenantStore.tenantConfig,
    () => {
      loadTenantTheme()
    },
    { deep: true, immediate: true }
  )
  
  return {
    currentTheme: readonly(currentTheme),
    themeVars,
    applyTheme,
    loadTenantTheme
  }
}
```

### 7.2 多语言支持
```typescript
// composables/useI18n.ts
import { ref, computed } from 'vue'
import { useTenantStore } from '@/stores/tenant'

interface Messages {
  [key: string]: {
    [locale: string]: string
  }
}

const messages: Messages = {
  'common.confirm': {
    'zh-CN': '确认',
    'en-US': 'Confirm',
    'ja-JP': '確認'
  },
  'common.cancel': {
    'zh-CN': '取消',
    'en-US': 'Cancel',
    'ja-JP': 'キャンセル'
  },
  'chat.input.placeholder': {
    'zh-CN': '输入消息...',
    'en-US': 'Type a message...',
    'ja-JP': 'メッセージを入力...'
  }
}

export function useI18n() {
  const tenantStore = useTenantStore()
  
  const currentLocale = computed(() => {
    return tenantStore.tenantConfig.language || 'zh-CN'
  })
  
  const t = (key: string, fallback?: string): string => {
    const message = messages[key]
    if (message && message[currentLocale.value]) {
      return message[currentLocale.value]
    }
    return fallback || key
  }
  
  const setLocale = (locale: string) => {
    tenantStore.updateTenantConfig({ language: locale })
  }
  
  return {
    currentLocale,
    t,
    setLocale
  }
}
```

## 8. 性能优化

### 8.1 组件懒加载
```typescript
// router/modules/admin.ts (优化版)
const adminRoutes: RouteRecordRaw[] = [
  {
    path: 'dashboard',
    name: 'AdminDashboard',
    component: () => import(
      /* webpackChunkName: "admin-dashboard" */ 
      '@/pages/admin/Dashboard.vue'
    ),
    meta: { title: '仪表板' }
  },
  {
    path: 'users',
    name: 'UserManagement', 
    component: () => import(
      /* webpackChunkName: "admin-users" */
      '@/pages/admin/UserManagement.vue'
    ),
    meta: { title: '用户管理' }
  }
]
```

### 8.2 虚拟滚动
```vue
<!-- components/common/VirtualList.vue -->
<template>
  <div 
    ref="containerRef"
    class="virtual-list"
    :style="{ height: containerHeight + 'px' }"
    @scroll="handleScroll"
  >
    <div :style="{ height: totalHeight + 'px', position: 'relative' }">
      <div
        v-for="item in visibleItems"
        :key="getItemKey(item)"
        :style="{
          position: 'absolute',
          top: item.top + 'px',
          left: 0,
          right: 0,
          height: itemHeight + 'px'
        }"
      >
        <slot :item="item.data" :index="item.index" />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'

interface Props {
  items: any[]
  itemHeight: number
  containerHeight: number
  getItemKey: (item: any) => string | number
  overscan?: number
}

const props = withDefaults(defineProps<Props>(), {
  overscan: 5
})

const containerRef = ref<HTMLElement>()
const scrollTop = ref(0)

const totalHeight = computed(() => props.items.length * props.itemHeight)

const visibleItems = computed(() => {
  const startIndex = Math.max(0, Math.floor(scrollTop.value / props.itemHeight) - props.overscan)
  const endIndex = Math.min(
    props.items.length - 1,
    Math.ceil((scrollTop.value + props.containerHeight) / props.itemHeight) + props.overscan
  )
  
  const items = []
  for (let i = startIndex; i <= endIndex; i++) {
    items.push({
      data: props.items[i],
      index: i,
      top: i * props.itemHeight
    })
  }
  
  return items
})

const handleScroll = (event: Event) => {
  const target = event.target as HTMLElement
  scrollTop.value = target.scrollTop
}

onMounted(() => {
  if (containerRef.value) {
    containerRef.value.addEventListener('scroll', handleScroll, { passive: true })
  }
})

onUnmounted(() => {
  if (containerRef.value) {
    containerRef.value.removeEventListener('scroll', handleScroll)
  }
})
</script>
```

## 9. 部署配置

### 9.1 环境变量配置
```bash
# .env.development
VITE_API_BASE_URL=http://localhost:8000/api
VITE_WS_URL=ws://localhost:8000/ws
VITE_APP_TITLE=ChatBot开发环境
VITE_ENABLE_MOCK=true

# .env.production
VITE_API_BASE_URL=/api
VITE_WS_URL=/ws
VITE_APP_TITLE=ChatBot
VITE_ENABLE_MOCK=false
```

### 9.2 构建脚本
```json
{
  "scripts": {
    "dev": "vite",
    "build": "vue-tsc --noEmit && vite build",
    "build:dev": "vite build --mode development",
    "build:staging": "vite build --mode staging",
    "preview": "vite preview",
    "lint": "eslint src --ext .vue,.js,.ts,.jsx,.tsx --fix",
    "type-check": "vue-tsc --noEmit"
  }
}
```

## 10. 总结

本文档详细设计了基于Vue3的客服系统前端架构，包括：

1. **技术栈选择**: Vue3 + TypeScript + Vite + Pinia + Element Plus
2. **项目结构**: 模块化、可维护的目录结构
3. **状态管理**: 基于Pinia的响应式状态管理
4. **路由设计**: 支持权限控制和懒加载的路由系统
5. **组件设计**: 可复用的聊天和知识库管理组件
6. **多租户支持**: 主题定制和多语言支持
7. **性能优化**: 虚拟滚动、代码分割等优化策略
8. **部署配置**: 环境变量和构建脚本配置

该架构设计确保了系统的可扩展性、可维护性和用户体验，为客服系统提供了强大的前端支持。