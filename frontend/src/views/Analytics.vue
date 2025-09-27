<template>
  <div style="display:flex;flex-direction:column;height:100%;">
    <div style="display:flex;align-items:center;gap:8px;padding:8px;border-bottom:1px solid var(--border);">
      <strong style="flex:1;">数据分析</strong>
      <Button label="返回聊天" icon="pi pi-arrow-left" class="p-button-outlined" @click="goChat" />
    </div>
    <div style="padding:12px;display:grid;grid-template-columns: repeat(3, 1fr);gap:12px;">
      <div v-for="(v,k) in counts" :key="k" style="border:1px solid var(--border);border-radius:8px;padding:12px;background:#0f1320;">
        <div class="muted" style="font-size:12px;">{{ k }}</div>
        <div style="font-size:20px;font-weight:bold;">{{ v }}</div>
      </div>
    </div>
    <div style="padding:12px;">
      <h3 class="title" style="font-size:16px;">工单状态</h3>
      <div style="display:flex;gap:8px;flex-wrap:wrap;">
        <div v-for="(v,k) in ticketByStatus" :key="k" style="border:1px solid var(--border);border-radius:8px;padding:8px;background:#0f1320;">
          <strong>{{ k }}</strong>: {{ v }}
        </div>
      </div>
    </div>
  </div>
  </template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import request from '../utils/request'
import Button from 'primevue/button'

const router = useRouter()
const counts = ref<Record<string, number>>({})
const ticketByStatus = ref<Record<string, number>>({})

const load = async () => {
  const { data } = await request.get('/analytics/summary')
  counts.value = data.counts || {}
  ticketByStatus.value = data.ticket_by_status || {}
}

const goChat = () => router.push('/chat')

onMounted(load)
</script>
