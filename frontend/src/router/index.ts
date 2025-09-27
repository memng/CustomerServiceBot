import { createRouter, createWebHistory } from 'vue-router'
import Landing from '../views/Landing.vue'
import Login from '../views/Login.vue'
import Chat from '../views/Chat.vue'
import Knowledge from '../views/Knowledge.vue'
import Agents from '../views/Agents.vue'
import Tickets from '../views/Tickets.vue'
import Admin from '../views/Admin.vue'
import Tenants from '../views/Tenants.vue'
import Analytics from '../views/Analytics.vue'
import { useAuthStore } from '../stores/auth'
import { isJwtExpired } from '../utils/jwt'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', component: Landing },
    { path: '/login', component: Login },
    { path: '/register', component: () => import('../views/Register.vue') },
    { path: '/tenant-register', component: () => import('../views/TenantRegister.vue') },
    { path: '/chat', component: Chat },
    { path: '/knowledge', component: Knowledge, meta: { requiresAdmin: true } },
    { path: '/agents', component: Agents, meta: { requiresAgent: true } },
    { path: '/tickets', component: Tickets, meta: { requiresRoles: ['agent','admin'] } },
    { path: '/admin', component: Admin, meta: { requiresAdmin: true } },
    { path: '/tenants', component: Tenants, meta: { requiresSuperAdmin: true } },
    { path: '/analytics', component: Analytics, meta: { requiresAdmin: true } }
  ]
})

router.beforeEach((to) => {
  const auth = useAuthStore()
  // If token exists but already expired, force logout and redirect
  if (auth.token && isJwtExpired(auth.token, 10)) { // small skew for safety
    auth.logout()
    if (!['/login','/register','/tenant-register','/'].includes(to.path)) return '/login?expired=1'
  }
  if (!['/','/login','/register','/tenant-register'].includes(to.path) && !auth.isAuthenticated) return '/login'
  if (to.path === '/' && auth.isAuthenticated) return '/chat'
  if (to.meta && (to.meta as any).requiresAdmin && !auth.isAdmin) return '/chat'
  if (to.meta && (to.meta as any).requiresSuperAdmin && !auth.isSuperAdmin) return '/chat'
  if (to.meta && (to.meta as any).requiresAgent && !(auth.role === 'agent')) return '/chat'
  if (to.meta && (to.meta as any).requiresRoles) {
    const roles = (to.meta as any).requiresRoles as string[]
    if (!roles.includes(auth.role)) return '/chat'
  }
})

export default router
