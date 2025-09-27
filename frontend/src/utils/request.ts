import axios from 'axios'
import { useAuthStore } from '../stores/auth'

const baseURL = (import.meta.env.VITE_API_BASE_URL as string | undefined) || '/api/v1'
// Helpful console for diagnosing .env loading issues in dev
if (import.meta.env.DEV) {
  // eslint-disable-next-line no-console
  console.info('[request] baseURL=', baseURL, 'VITE_API_BASE_URL=', import.meta.env.VITE_API_BASE_URL)
}

const instance = axios.create({
  baseURL,
  timeout: 10000
})

instance.interceptors.request.use((config) => {
  const auth = useAuthStore()
  if (auth.token) {
    config.headers = config.headers || {}
    config.headers['Authorization'] = `Bearer ${auth.token}`
  }
  if (auth.tenantId) {
    config.headers = config.headers || {}
    config.headers['X-Tenant-ID'] = auth.tenantId
  }
  return config
})

let handlingAuthError = false

instance.interceptors.response.use(
  (r) => r,
  (err) => {
    if (import.meta.env.DEV) {
      // eslint-disable-next-line no-console
      console.warn('[request:error]', err?.response?.status, err?.response?.data || err?.message)
    }
    const status = err?.response?.status
    if ((status === 401 || status === 403) && !handlingAuthError) {
      handlingAuthError = true
      try {
        const auth = useAuthStore()
        auth.logout()
      } finally {
        // Best-effort user feedback + redirect to login
        if (typeof window !== 'undefined') {
          try { alert('登录已过期，请重新登录') } catch {}
          const dest = '/login?expired=1'
          if (location.pathname + location.search !== dest) {
            location.href = dest
          }
        }
        setTimeout(() => { handlingAuthError = false }, 500)
      }
    }
    return Promise.reject(err)
  }
)

export default instance
