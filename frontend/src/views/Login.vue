<template>
  <div class="container-center">
    <form class="card" style="width: 380px;" @submit.prevent="onSubmit">
      <div class="title">登录</div>
      <div class="subtitle">用户 / 客服 / 管理员共用登录</div>
      <div v-if="expired" style="margin:8px 0 12px; padding:8px 10px; border-radius:8px; border:1px solid rgba(255,99,99,0.4); background: rgba(255,99,99,0.06); color:#ffb3b3;">
        登录已过期，请重新登录
      </div>

      <div style="margin-bottom:12px;">
        <label class="label">租户ID/编码（可选）</label>
        <input class="input" v-model="tenantKey" placeholder="示例：123 或 system；留空则使用 demo" />
      </div>
      <div style="margin-bottom:12px;">
        <label class="label">用户名</label>
        <input class="input" v-model="username" required placeholder="demo" />
      </div>
      <div style="margin-bottom:16px;">
        <label class="label">密码</label>
        <input class="input" type="password" v-model="password" required placeholder="demo" />
      </div>
      <button class="btn btn-primary" type="submit" style="width:100%;">登录</button>
      <p class="muted" style="margin-top:8px;">未配置租户时可使用 demo/demo 并留空租户（开发环境）</p>
      <p style="margin-top:8px;">
        没有账号？<router-link class="link" to="/register">在现有租户内注册</router-link>
      </p>
      <p style="margin-top:4px;">
        企业管理员？<router-link class="link" to="/tenant-register">租户自助注册</router-link>
      </p>
    </form>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import request from '../utils/request'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()

const tenantKey = ref('')
const username = ref('demo')
const password = ref('demo')

const expired = computed(() => route.query.expired === '1' || route.query.expired === 1)

const onSubmit = async () => {
  try {
    const payload: any = { username: username.value, password: password.value }
    if (tenantKey.value) {
      if (/^\d+$/.test(tenantKey.value)) payload.tenant_id = Number(tenantKey.value)
      else payload.tenant_code = tenantKey.value.trim()
    }
    // 1) Login to get token
    const { data } = await request.post('/auth/login', payload)
    const token: string = data.access_token
    // 2) Resolve tenant id from /auth/me (authoritative), using the fresh token
    const me = await request.get('/auth/me', { headers: { Authorization: `Bearer ${token}` } })
    const resolvedTenantId = String(me.data.tenant_id || '')
    // 3) Save auth and go to chat
    auth.setAuth(token, resolvedTenantId, me.data.username, me.data.role)
    router.push('/chat')
  } catch (e: any) {
    alert(e?.response?.data?.detail || e?.message || '登录失败')
  }
}
</script>
