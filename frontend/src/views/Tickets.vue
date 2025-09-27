<template>
  <Shell>
    <div class="card" style="padding:16px;">
      <div class="title" style="margin-bottom:12px;">工单</div>
      <div style="display:flex;gap:8px;align-items:center;margin-bottom:12px;">
        <Dropdown v-model="statusFilter" :options="statusOptions" optionLabel="label" optionValue="value" placeholder="全部状态" style="width: 200px;" />
        <Dropdown v-model.number="assignedAgentId" :options="agentDropdownOptions" optionLabel="label" optionValue="value" placeholder="全部客服" style="width: 200px;" />
        <Button label="筛选" icon="pi pi-filter" @click="load" />
      </div>
      <div v-for="t in tickets" :key="t.id" style="border:1px solid var(--border);border-radius:10px;padding:12px;margin-bottom:10px;background:#0f1320;display:flex;align-items:flex-start;gap:12px;">
        <div style="flex:1;">
          <strong>#{{ t.id }}</strong> {{ t.title }}
          <div class="muted">状态：{{ t.status }} | 优先级：{{ t.priority }} | 会话：{{ t.session_id }}</div>
          <div class="muted">分配客服：{{ t.assigned_agent_id || '-' }}</div>
          <div style="margin-top:8px;">
            <button class="btn" @click="showMessages(t)">查看消息</button>
            <button v-if="isAgent && !t.assigned_agent_id" class="btn" style="margin-left:8px;" @click="take(t)">接单</button>
          </div>
        </div>
        <div style="display:flex;gap:6px;align-items:center;">
          <Dropdown v-model="t.nextStatus" :options="statusUpdateOptions" optionLabel="label" optionValue="value" style="width: 180px;" />
          <Button label="更新" icon="pi pi-check" @click="updateStatus(t)" />
          <template v-if="isAdmin">
            <Dropdown v-model.number="t.assignTo" :options="agentDropdownOptions.filter(o => o.value)" optionLabel="label" optionValue="value" style="width: 200px;" />
            <Button label="分配" icon="pi pi-user-plus" @click="assign(t)" />
          </template>
        </div>
      </div>
      <div v-if="messages.length || selectedTicket" style="border:1px solid var(--border);border-radius:10px;padding:12px;background:#0f1320;">
        <div v-if="selectedTicket" class="muted" style="margin-bottom:8px;">会话：{{ selectedTicket.session_id }}（工单 #{{ selectedTicket.id }}）</div>
        <div v-for="m in messages" :key="m.id" style="margin:4px 0;">
          <b>{{ m.sender_type }}:</b> {{ m.content }}
        </div>
        <div v-if="canReply" style="display:flex;gap:8px;margin-top:8px;align-items:center;">
          <InputText v-model="replyText" placeholder="回复消息..." style="flex:1;" />
          <Button label="发送" icon="pi pi-send" @click="reply" />
        </div>
      </div>
    </div>
  </Shell>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import request from '../utils/request'
import Shell from '../components/Shell.vue'
import { useAuthStore } from '../stores/auth'
import { decodeJwt } from '../utils/jwt'
import Dropdown from 'primevue/dropdown'
import Button from 'primevue/button'
import InputText from 'primevue/inputtext'

const statusFilter = ref('')
const tickets = ref<any[]>([])
const agents = ref<any[]>([])
const assignedAgentId = ref<number>(0)
const messages = ref<any[]>([])
const selectedTicket = ref<any | null>(null)
const replyText = ref('')
const auth = useAuthStore()
const isAdmin = computed(() => auth.isAdmin)
const isAgent = computed(() => auth.role === 'agent')
const myUid = computed(() => {
  const payload = auth.token ? decodeJwt(auth.token) : null
  return payload?.uid ? Number(payload.uid) : 0
})
const myAgentId = computed(() => {
  const uid = myUid.value
  if (!uid) return 0
  const mine = agents.value.find((a: any) => a.user_id === uid)
  return mine ? Number(mine.id) : 0
})
const canReply = computed(() => {
  if (!selectedTicket.value) return false
  if (isAdmin.value) return true
  if (isAgent.value && selectedTicket.value.assigned_agent_id && selectedTicket.value.assigned_agent_id === myAgentId.value) return true
  return false
})

const statusOptions = [
  { label: '全部状态', value: '' },
  { label: 'pending', value: 'pending' },
  { label: 'assigned', value: 'assigned' },
  { label: 'in_progress', value: 'in_progress' },
  { label: 'resolved', value: 'resolved' },
  { label: 'closed', value: 'closed' },
  { label: 'cancelled', value: 'cancelled' }
]
const statusUpdateOptions = [
  { label: 'in_progress', value: 'in_progress' },
  { label: 'resolved', value: 'resolved' },
  { label: 'closed', value: 'closed' }
]
const agentDropdownOptions = computed(() => {
  return [{ label: '全部客服', value: 0 }].concat(agents.value.map((a: any) => ({ label: a.name, value: a.id })))
})

const load = async () => {
  const params: any = {}
  if (statusFilter.value) params.status_filter = statusFilter.value
  if (assignedAgentId.value) params.assigned_agent_id = assignedAgentId.value
  const { data } = await request.get('/tickets/', { params })
  tickets.value = data.map((x: any) => ({ ...x, nextStatus: 'in_progress' }))
}

const updateStatus = async (t: any) => {
  await request.post(`/tickets/${t.id}/status`, { status: t.nextStatus })
  await load()
}

const assign = async (t: any) => {
  await request.post(`/tickets/${t.id}/assign`, { agent_id: t.assignTo })
  await load()
}

const loadAgents = async () => {
  const { data } = await request.get('/agents/list')
  agents.value = data
}

const showMessages = async (t: any) => {
  selectedTicket.value = t
  const { data } = await request.get(`/chat/sessions/${t.session_id}/messages`)
  messages.value = data
}

const take = async (t: any) => {
  await request.post(`/tickets/${t.id}/take`)
  await load()
  const updated = tickets.value.find((x: any) => x.id === t.id)
  if (updated) selectedTicket.value = updated
}

const reply = async () => {
  if (!selectedTicket.value || !replyText.value) return
  await request.post(`/tickets/${selectedTicket.value.id}/reply`, { content: replyText.value })
  replyText.value = ''
  await showMessages(selectedTicket.value)
}

onMounted(load)
onMounted(loadAgents)
</script>
