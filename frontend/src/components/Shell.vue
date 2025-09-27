<template>
  <div style="min-height:100%;display:flex;flex-direction:column;">
    <Menubar :model="items" class="app-menubar" :style="{ borderBottom: '1px solid var(--border)' }">
      <template #start>
        <div class="title" style="display:flex;align-items:center;gap:8px;">
          <i class="pi pi-comments" style="font-size: 1.2rem;"></i>
          Customer Service Bot
        </div>
      </template>
      <template #end>
        <div class="user-area">
          <span class="subtitle user-label">{{ auth.username }} · {{ auth.role || 'user' }}</span>
          <Button label="退出" class="p-button-outlined" size="small" @click="logout" />
        </div>
      </template>
    </Menubar>
    <main style="padding:16px;min-width:0;flex:1;overflow:hidden;display:flex;flex-direction:column;min-height:0;">
      <slot />
    </main>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import Menubar from 'primevue/menubar'
import Button from 'primevue/button'

const router = useRouter()
const auth = useAuthStore()

const go = (path: string) => () => router.push(path)

const items = computed(() => {
  const list: any[] = []
  list.push({ label: '聊天', icon: 'pi pi-comments', command: go('/chat') })
  if (auth.isAdmin) {
    list.push({ label: '知识库', icon: 'pi pi-book', command: go('/knowledge') })
    list.push({ label: '管理员', icon: 'pi pi-user', command: go('/admin') })
    list.push({ label: '分析', icon: 'pi pi-chart-line', command: go('/analytics') })
  }
  if (auth.isAdmin || auth.role === 'agent') {
    list.push({ label: '工单', icon: 'pi pi-inbox', command: go('/tickets') })
  }
  if (auth.role === 'agent') {
    list.push({ label: '客服', icon: 'pi pi-users', command: go('/agents') })
  }
  if (auth.isSuperAdmin) {
    list.push({ label: '租户', icon: 'pi pi-building', command: go('/tenants') })
  }
  return list
})

const logout = () => { auth.logout(); location.href = '/login' }
</script>

<style scoped>
.app-menubar {
  background: rgba(0,0,0,0.2);
  backdrop-filter: blur(6px);
  border: none;
}
.user-area { margin-left: auto; display: flex; gap: 8px; align-items: center; }
.app-menubar .user-label { margin: 0; line-height: 1; }
</style>
