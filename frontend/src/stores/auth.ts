import { defineStore } from 'pinia'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('token') || '',
    tenantId: localStorage.getItem('tenantId') || '',
    username: localStorage.getItem('username') || '',
    role: localStorage.getItem('role') || ''
  }),
  getters: {
    isAuthenticated: (s) => !!s.token && !!s.tenantId,
    isAdmin: (s) => s.role === 'admin',
    isSuperAdmin: (s) => s.role === 'superadmin'
  },
  actions: {
    setAuth(token: string, tenantId: string, username?: string, role?: string) {
      this.token = token
      this.tenantId = tenantId
      if (username) this.username = username
      if (role) this.role = role
      localStorage.setItem('token', token)
      localStorage.setItem('tenantId', tenantId)
      if (username) localStorage.setItem('username', username)
      if (role) localStorage.setItem('role', role)
    },
    logout() {
      this.token = ''
      this.tenantId = ''
      this.username = ''
      this.role = ''
      localStorage.removeItem('token')
      localStorage.removeItem('tenantId')
      localStorage.removeItem('username')
      localStorage.removeItem('role')
    }
  }
})
