<template>
  <div class="container-center">
    <div class="card" style="max-width:980px;width:100%;">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:16px;margin-bottom:20px;">
        <div>
          <div class="title">Customer Service Bot</div>
          <div class="subtitle">多租户客服平台 · 智能对话 · 工单管理</div>
        </div>
        <router-link class="btn" to="/login">立即登录</router-link>
      </div>

      <div class="grid grid-3">
        <div class="card" style="padding:18px;">
          <div class="title" style="font-size:18px;">已有账号</div>
          <p class="subtitle">进入工作台（用户/客服/管理员共用登录）</p>
          <router-link class="btn btn-primary" to="/login" style="width:100%;">登录</router-link>
        </div>

        <div class="card" style="padding:18px;">
          <div class="title" style="font-size:18px;">加入现有租户</div>
          <p class="subtitle">已有租户ID，由租户管理员审核</p>
          <router-link class="btn" to="/register" style="width:100%;">租户内注册</router-link>
        </div>

        <div class="card" style="padding:18px;">
          <div class="title" style="font-size:18px;">新租户入驻</div>
          <p class="subtitle">企业/团队首次使用，邮箱验证后等待审批</p>
          <router-link class="btn" to="/tenant-register" style="width:100%;">租户自助注册</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
</script>

