<template>
  <Shell>
    <div class="card" style="padding:16px;">
      <div class="title" style="margin-bottom:12px;">客服</div>
      <div style="display:flex;gap:16px;">
        <form @submit.prevent="registerAgent" style="width:360px;border:1px solid var(--border);border-radius:10px;padding:12px;background:#0f1320;">
          <div class="title" style="font-size:16px;">注册为客服</div>
          <input class="input" v-model="name" placeholder="名称" style="width:100%;margin:8px 0;" />
          <button class="btn btn-primary" type="submit">注册</button>
        </form>
        <div style="flex:1;">
          <div style="display:flex;gap:8px;align-items:center;margin-bottom:8px;">
            <select class="input" v-model="status" style="width:180px;">
              <option value="available">available</option>
              <option value="away">away</option>
              <option value="busy">busy</option>
            </select>
            <button class="btn" @click="updateStatus">更新状态</button>
          </div>
          <div v-for="a in agents" :key="a.id" style="border:1px solid var(--border);border-radius:10px;padding:12px;margin-bottom:10px;background:#0f1320;">
            <strong>{{ a.name }}</strong> - <span class="muted">{{ a.status }}</span>
          </div>
        </div>
      </div>
    </div>
  </Shell>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import request from '../utils/request'
import Shell from '../components/Shell.vue'

const name = ref('Demo Agent')
const status = ref('available')
const agents = ref<any[]>([])

const load = async () => {
  const { data } = await request.get('/agents/list')
  agents.value = data
}

const registerAgent = async () => {
  await request.post('/agents/register', { name: name.value })
  await load()
}

const updateStatus = async () => {
  await request.post('/agents/status', { status: status.value })
  await load()
}

onMounted(load)
</script>
