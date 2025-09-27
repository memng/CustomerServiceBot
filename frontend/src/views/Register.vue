<template>
  <div class="container-center">
    <form class="card" style="width:420px;" @submit.prevent="onRegister">
      <div class="title">租户内注册</div>
      <div class="subtitle">加入已有租户，由租户管理员审核</div>
      <div style="margin-bottom:12px;">
        <label class="label">租户ID/编码</label>
        <input class="input" v-model="tenantKey" placeholder="示例：123 或 demo；留空则使用/创建 demo 租户" />
      </div>
      <div style="margin-bottom:12px;">
        <label class="label">用户名</label>
        <input class="input" v-model="username" required placeholder="例如：alice" />
      </div>
      <div style="margin-bottom:12px;">
        <label class="label">邮箱</label>
        <input class="input" v-model="email" type="email" required placeholder="user@example.com" />
      </div>
      <div style="margin-bottom:12px;display:flex;gap:8px;align-items:center;">
        <div style="flex:1;">
          <label class="label">验证码</label>
          <input class="input" v-model="code" required placeholder="6位验证码" />
        </div>
        <button class="btn" type="button" @click="sendCode" :disabled="sending || countdown>0" style="height:38px;margin-top:18px;">
          {{ countdown>0 ? `重发(${countdown}s)` : (sending ? '发送中...' : '发送验证码') }}
        </button>
      </div>
      <div style="margin-bottom:16px;">
        <label class="label">密码</label>
        <input class="input" type="password" v-model="password" required placeholder="至少 1 个字符" />
      </div>
      <button class="btn btn-primary" type="submit" style="width:100%;">提交注册</button>
      <p class="muted" style="margin-top:8px;">
        已有账号？<router-link class="link" to="/login">去登录</router-link>
      </p>
      <p>需要新建租户？<router-link class="link" to="/tenant-register">租户自助注册</router-link></p>
      <p v-if="msg" style="color:#2b7a0b;margin-top:6px;">{{ msg }}</p>
      <p v-if="err" style="color:#c0392b;margin-top:6px;">{{ err }}</p>
    </form>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import request from '../utils/request'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const auth = useAuthStore()

const tenantKey = ref('')
const username = ref('')
const email = ref('')
const code = ref('')
const password = ref('')
const sending = ref(false)
const countdown = ref(0)
const timer = ref<number | null>(null)
const msg = ref('')
const err = ref('')

const startCountdown = (sec: number) => {
  countdown.value = sec
  if (timer.value) window.clearInterval(timer.value)
  timer.value = window.setInterval(() => {
    countdown.value -= 1
    if (countdown.value <= 0 && timer.value) {
      window.clearInterval(timer.value)
      timer.value = null
    }
  }, 1000)
}

const sendCode = async () => {
  err.value = ''
  msg.value = ''
  if (!email.value) { err.value = '请先填写邮箱'; return }
  try {
    sending.value = true
    const payload: any = { email: email.value }
    if (tenantKey.value) {
      if (/^\d+$/.test(tenantKey.value)) payload.tenant_id = Number(tenantKey.value)
      else payload.tenant_code = tenantKey.value.trim()
    }
    await request.post('/auth/register/send-code', payload)
    msg.value = '验证码已发送，请查收邮箱（开发环境下会打印到后端控制台）'
    startCountdown(60)
  } catch (e: any) {
    err.value = e?.response?.data?.detail || e?.message || '发送失败'
  } finally {
    sending.value = false
  }
}

const onRegister = async () => {
  err.value = ''
  msg.value = ''
  if (!username.value || !email.value || !code.value || !password.value) { err.value = '请完整填写表单'; return }
  try {
    const payload: any = { username: username.value, email: email.value, password: password.value, code: code.value }
    if (tenantKey.value) {
      if (/^\d+$/.test(tenantKey.value)) payload.tenant_id = Number(tenantKey.value)
      else payload.tenant_code = tenantKey.value.trim()
    }
    const { data } = await request.post('/auth/register', payload)
    msg.value = data?.message || '注册已提交，请等待租户管理员审核后再登录'
  } catch (e: any) {
    err.value = e?.response?.data?.detail || e?.message || '注册失败'
  }
}
</script>
