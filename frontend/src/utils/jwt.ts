// Minimal JWT helpers to check expiry without extra deps

export function decodeJwt(token: string): Record<string, any> | null {
  try {
    const parts = token.split('.')
    if (parts.length !== 3) return null
    const payload = parts[1]
    // base64url -> base64
    const normalized = payload.replace(/-/g, '+').replace(/_/g, '/')
    const padLen = (4 - (normalized.length % 4)) % 4
    const padded = normalized + '='.repeat(padLen)
    const json = atob(padded)
    return JSON.parse(json)
  } catch {
    return null
  }
}

export function isJwtExpired(token: string, skewSeconds = 0): boolean {
  const data = decodeJwt(token)
  if (!data || typeof data.exp !== 'number') return false
  const nowSec = Math.floor(Date.now() / 1000)
  return nowSec >= (data.exp - skewSeconds)
}

