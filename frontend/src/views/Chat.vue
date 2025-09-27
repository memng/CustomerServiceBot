<template>
  <Shell>
    <div style="display:flex; gap:12px; flex:1 1 auto; min-height:0;">
      <aside style="flex:0 0 300px; width:300px; min-width:300px; border-right:1px solid var(--border); padding:8px; display:flex; flex-direction:column; min-height:0;">
        <Button label="新建对话" icon="pi pi-plus" class="p-button" @click="createConversation" style="width:100%;margin-bottom:12px;" />
        <div style="flex:1 1 auto; overflow:auto; min-height:0;">
          <div v-for="c in conversations" :key="c.id"
               :style="{padding:'8px',border:'1px solid var(--border)',borderRadius:'8px',marginBottom:'8px',background: current?.id===c.id ? '#0f1320':''}">
            <div style="display:flex; align-items:center; gap:8px;">
              <template v-if="!c._edit">
                <a @click.prevent="selectConversation(c)" class="link" href="#" style="flex:1; text-decoration:none;">{{ c.title || '未命名' }}</a>
                <Button icon="pi pi-pencil" text rounded size="small" @click="startEdit(c)" />
              </template>
              <template v-else>
                <InputText v-model.trim="c._newTitle" placeholder="会话名称" style="flex:1;" />
                <Button icon="pi pi-check" rounded size="small" @click="saveTitle(c)" />
                <Button icon="pi pi-times" text rounded size="small" @click="cancelEdit(c)" />
              </template>
            </div>
            <small class="muted">{{ c.session_id }}</small>
          </div>
        </div>
      </aside>

      <main style="flex:1 1 auto; display:flex; flex-direction:column; padding:8px; min-height:0;">
        <div v-if="transferTicketId" style="margin-bottom:8px;border:1px dashed var(--border);border-radius:10px;padding:8px;background:#101528;">
          已为您创建人工工单：#{{ transferTicketId }}。客服稍后会接入。
        </div>
        <div ref="boxRef" style="flex:1;overflow:auto;border:1px solid var(--border);border-radius:12px;padding:12px;background:#0f1320;">
          <div v-for="m in messages" :key="m.id" :style="{margin:'8px 0'}">
            <b>{{ m.sender_type }}:</b> {{ m.content }}
          </div>
        </div>
        <form @submit.prevent="send" style="display:flex; gap:8px; margin-top:8px; margin-bottom:12px; align-items:center;">
          <InputText v-model="text" placeholder="输入消息..." style="flex:1;" />
          <Button label="转人工" type="button" class="p-button-outlined" @click="transfer" />
          <Button label="发送" type="submit" />
        </form>
      </main>
    </div>
  </Shell>
</template>

<script setup lang="ts">
import { onMounted, ref, nextTick } from 'vue'
import request from '../utils/request'
import { useAuthStore } from '../stores/auth'
import Shell from '../components/Shell.vue'
import InputText from 'primevue/inputtext'
import Button from 'primevue/button'

const auth = useAuthStore()
const conversations = ref<any[]>([])
const current = ref<any | null>(null)
const messages = ref<any[]>([])
const text = ref('')
const isSending = ref(false)
const transferTicketId = ref<number | null>(null)
let ws: WebSocket | null = null
const boxRef = ref<HTMLDivElement | null>(null)
const scrollToBottom = async () => {
  await nextTick()
  const el = boxRef.value
  if (!el) return
  try { el.scrollTop = el.scrollHeight } catch {}
}

const listConversations = async () => {
  const { data } = await request.get('/chat/conversations')
  conversations.value = data.map((c: any) => ({ ...c, _edit: false, _newTitle: c.title || '' }))
  if (!current.value && data.length) {
    current.value = data[0]
    await loadMessages(current.value.id)
  }
}

const createConversation = async () => {
  const { data } = await request.post('/chat/conversations', { title: '新对话' })
  conversations.value.unshift(data)
  current.value = data
  messages.value = []
}

const selectConversation = async (c: any) => {
  current.value = c
  await loadMessages(c.id)
}

const loadMessages = async (conversationId: number) => {
  const { data } = await request.get(`/chat/conversations/${conversationId}/messages`)
  messages.value = data
}

const delay = (ms: number) => new Promise((r) => setTimeout(r, ms))

const pollForAI = async (conversationId: number) => {
  // Light polling fallback in case WS notify isn't available
  for (let i = 0; i < 6; i++) {
    await delay(800)
    try { await loadMessages(conversationId) } catch {}
  }
}

const send = async () => {
  if (!current.value || !text.value || isSending.value) return
  const convId = current.value.id
  const userText = text.value
  // Optimistic UI: show user message immediately
  const tempId = 'temp-' + Date.now()
  messages.value.push({ id: tempId, sender_type: 'user', content: userText, created_at: new Date().toISOString(), _temp: true })
  text.value = ''
  isSending.value = true
  try {
    await request.post(`/chat/conversations/${convId}/messages`, { content: userText })
  } catch (e) {
    // 回滚临时消息显示
    messages.value = messages.value.filter((m) => m.id !== tempId)
    throw e
  } finally {
    isSending.value = false
  }
  // 初次刷新（应当很快返回用户消息）
  await loadMessages(convId)
  // 轻量轮询几次，尽快拉取到 AI 回复（不阻塞 UI）
  pollForAI(convId)
  // 刷新列表以便显示自动摘要生成的标题
  try { await listConversations() } catch {}
}

const connectWS = () => {
  // Build WS base. If VITE_WS_URL is set (e.g., '/ws'), use it; otherwise use current host + '/ws'.
  const base = (import.meta.env.VITE_WS_URL as string | undefined)
    || ((location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/ws')
  const qs = new URLSearchParams()
  if (auth.tenantId) qs.set('tenant', String(auth.tenantId))
  if (auth.token) qs.set('token', auth.token)
  const url = `${base.replace(/\/$/, '')}/chat?${qs.toString()}`
  ws = new WebSocket(url)
  ws.onmessage = async (ev) => {
    try {
      const data = JSON.parse(ev.data)
      if ((data.ai_response || data.type === 'new_message') && current.value) {
        // 仅在通知里包含当前会话时刷新，避免无关刷新
        if (data.conversation_id && data.conversation_id !== current.value.id) return
        // 如果服务端带了 message 负载，直接追加，减少一次请求
        if (data.message && data.message.sender_type && data.message.content) {
          try { messages.value.push({ ...data.message }) } catch {}
        } else {
          // 收到 WS 通知时，以服务端状态为准刷新
          await loadMessages(current.value.id)
        }
        // 也刷新对话列表以反映标题更新
        try { await listConversations() } catch {}
        scrollToBottom()
      }
      // 流式事件处理
      if (current.value && data.conversation_id === current.value.id) {
        if (data.type === 'ai_stream_start' && data.message_id) {
          messages.value.push({ id: data.message_id, sender_type: 'ai', content: '' })
          scrollToBottom()
        } else if (data.type === 'ai_stream_delta' && data.message_id && typeof data.delta === 'string') {
          const m = messages.value.find((x: any) => x.id === data.message_id)
          if (m) m.content = (m.content || '') + data.delta
          scrollToBottom()
        } else if (data.type === 'ai_stream_end' && data.message_id) {
          const m = messages.value.find((x: any) => x.id === data.message_id)
          if (m && typeof data.content === 'string') m.content = data.content
          scrollToBottom()
        }
      }
      if (data.type === 'ticket_created' && current.value && data.session_id === current.value.session_id) {
        transferTicketId.value = Number(data.ticket_id) || null
      }
    } catch {
      // ignore
    }
  }
}

// logout is handled by Shell

onMounted(async () => {
  await listConversations()
  connectWS()
})

const startEdit = (c: any) => { c._newTitle = c.title || ''; c._edit = true }
const cancelEdit = (c: any) => { c._edit = false }
const saveTitle = async (c: any) => {
  const title = (c._newTitle || '').trim()
  if (!title) return
  await request.put(`/chat/conversations/${c.id}/title`, { title })
  c._edit = false
  await listConversations()
}
const transfer = async () => {
  if (!current.value) return
  const { data } = await request.post(`/chat/conversations/${current.value.id}/transfer`)
  transferTicketId.value = Number(data?.ticket_id) || null
}
</script>
