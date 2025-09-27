<template>
  <Shell>
    <div class="card" style="padding:16px;">
      <div class="title" style="margin-bottom:12px;">管理员：用户管理</div>
      <DataTable :value="users" dataKey="id" :paginator="true" :rows="10">
        <Column field="id" header="#" style="width:80px" />
        <Column field="username" header="用户名" />
        <Column field="role" header="角色" style="width:220px;">
          <template #body="{ data }">
            <Dropdown v-model="data.nextRole" :options="roleOptions" optionLabel="label" optionValue="value" style="width: 180px;" />
          </template>
        </Column>
        <Column field="status" header="状态" style="width:200px;">
          <template #body="{ data }">
            <Dropdown v-model.number="data.nextStatus" :options="statusOptions" optionLabel="label" optionValue="value" style="width:160px;" />
          </template>
        </Column>
        <Column header="操作" style="width: 220px;">
          <template #body="{ data }">
            <div style="display:flex; gap:8px;">
              <Button label="更新角色" size="small" @click="updateRole(data)" />
              <Button label="更新状态" size="small" @click="updateStatus(data)" />
            </div>
          </template>
        </Column>
      </DataTable>
    </div>
  </Shell>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import request from '../utils/request'
import Shell from '../components/Shell.vue'

// PrimeVue components
import DataTable from 'primevue/datatable'
import Column from 'primevue/column'
import Dropdown from 'primevue/dropdown'
import Button from 'primevue/button'

const users = ref<any[]>([])

const roleOptions = [
  { label: 'user', value: 'user' },
  { label: 'agent', value: 'agent' },
  { label: 'admin', value: 'admin' }
]
const statusOptions = [
  { label: '启用', value: 1 },
  { label: '禁用', value: 0 }
]

const load = async () => {
  const { data } = await request.get('/admin/users')
  users.value = data.map((x: any) => ({ ...x, nextRole: x.role, nextStatus: x.status }))
}

const updateRole = async (u: any) => {
  await request.post(`/admin/users/${u.id}/role`, { role: u.nextRole })
  await load()
}

const updateStatus = async (u: any) => {
  await request.post(`/admin/users/${u.id}/status`, { status: u.nextStatus })
  await load()
}

onMounted(load)
</script>
