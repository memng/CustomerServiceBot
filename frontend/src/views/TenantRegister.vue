<template>
  <div class="container-center">
    <form class="card" style="width: 460px;" @submit.prevent="onSubmit">
      <div class="title">租户自助注册</div>
      <div class="subtitle">企业/团队首次使用，邮箱验证后等待审批</div>
      <div style="margin-bottom:12px;">
        <label class="label">企业/团队名称</label>
        <input class="input" v-model="tenantName" required placeholder="如：Acme 公司" />
      </div>
      <div style="margin-bottom:12px;">
        <label class="label">管理员用户名</label>
        <input class="input" v-model="username" required placeholder="如：admin" />
      </div>
      <div style="margin-bottom:12px;">
        <label class="label">管理员邮箱</label>
        <input class="input" v-model="email" type="email" required placeholder="admin@example.com" />
      </div>
      <div style="margin-bottom:12px;display:flex;gap:8px;align-items:center;">
        <div style="flex:1;">
          <label class="label">邮箱验证码</label>
          <input class="input" v-model="code" required placeholder="6位验证码" />
        </div>
        <button class="btn" type="button" @click="sendCode" :disabled="sending || countdown>0" style="height:38px;margin-top:18px;">
          {{ countdown>0 ? `重发(${countdown}s)` : (sending ? '发送中...' : '发送验证码') }}
        </button>
      </div>
      <div style="margin-bottom:16px;">
        <label class="label">管理员密码</label>
        <input class="input" type="password" v-model="password" required placeholder="至少 1 个字符" />
      </div>
      <button class="btn btn-primary" type="submit" style="width:100%;">提交注册</button>
      <p v-if="success" style="color:#8dd08a;margin-top:8px;">{{ success }}</p>
      <p v-if="error" style="color:#ff6b6b;margin-top:8px;">{{ error }}</p>
      <p style="margin-top:8px;">已提交？<router-link class="link" to="/login">去登录</router-link></p>
    </form>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import request from '../utils/request'

const tenantName = ref('')
const username = ref('')
const email = ref('')
const code = ref('')
const password = ref('')
const success = ref('')
const error = ref('')
const sending = ref(false)
const countdown = ref(0)
let timer: number | null = null

const startCountdown = (sec: number) => {
  countdown.value = sec
  if (timer) window.clearInterval(timer)
  timer = window.setInterval(() => {
    countdown.value -= 1
    if (countdown.value <= 0 && timer) {
      window.clearInterval(timer)
      timer = null
    }
  }, 1000)
}

const sendCode = async () => {
  error.value = ''
  success.value = ''
  if (!email.value) { error.value = '请先填写邮箱'; return }
  try {
    sending.value = true
    await request.post('/auth/tenant/register/send-code', { email: email.value })
    success.value = '验证码已发送，请查收邮箱（开发环境下会打印在后端控制台）'
    startCountdown(60)
  } catch (e: any) {
    error.value = e?.response?.data?.detail || e?.message || '发送失败'
  } finally {
    sending.value = false
  }
}

const onSubmit = async () => {
  error.value = ''
  success.value = ''
  if (!tenantName.value || !username.value || !email.value || !password.value || !code.value) {
    error.value = '请完整填写表单'
    return
  }
  try {
    const payload = {
      tenant_name: tenantName.value,
      username: username.value,
      email: email.value,
      password: password.value,
      code: code.value
    }
    const { data } = await request.post('/auth/tenant/register', payload)
    const tenantCodeInfo = data?.tenant_code ? `（租户编码：${data.tenant_code}）` : ''
    success.value = `注册已提交，请等待超级管理员审核后再登录${tenantCodeInfo}`
  } catch (e: any) {
    error.value = e?.response?.data?.detail || e?.message || '提交失败'
  }
}
</script>
