<template>
  <Shell>
    <div class="grid" style="grid-template-columns: 380px 1fr; gap: 16px;">
      <!-- Create Tenant Form -->
      <form class="card" style="padding:16px;" @submit.prevent="create">
        <div class="title" style="margin-bottom:12px;">创建租户</div>
        <div class="grid" style="grid-template-columns: 1fr; gap: 10px;">
          <div>
            <label class="label">Code（唯一）</label>
            <InputText v-model.trim="form.code" placeholder="e.g. acme" />
          </div>
          <div>
            <label class="label">名称</label>
            <InputText v-model.trim="form.name" placeholder="租户名称" />
          </div>
          <div>
            <label class="label">联系人姓名</label>
            <InputText v-model.trim="form.contact_name" placeholder="可选" />
          </div>
          <div>
            <label class="label">联系人邮箱</label>
            <InputText v-model.trim="form.contact_email" placeholder="可选" />
          </div>
          <div>
            <label class="label">联系电话</label>
            <InputText v-model.trim="form.contact_phone" placeholder="可选" />
          </div>
          <div>
            <label class="label">域名</label>
            <InputText v-model.trim="form.domain" placeholder="e.g. acme.com（可选）" />
          </div>
          <div>
            <label class="label">描述</label>
            <Textarea rows="3" v-model.trim="form.description" placeholder="可选" />
          </div>
          <div class="title" style="margin-top:6px; font-size:16px;">管理员账号</div>
          <div>
            <label class="label">用户名</label>
            <InputText v-model.trim="form.admin_username" placeholder="admin 用户名" />
          </div>
          <div>
            <label class="label">邮箱</label>
            <InputText v-model.trim="form.admin_email" placeholder="可选" />
          </div>
          <div>
            <label class="label">密码</label>
            <Password v-model="form.admin_password" toggleMask :feedback="false" :inputStyle="{ width: '100%' }"/>
          </div>
          <div>
            <label class="label">确认密码</label>
            <Password v-model="form.admin_password_confirm" toggleMask :feedback="false" :inputStyle="{ width: '100%' }"/>
          </div>
          <Button type="submit" label="创建" :disabled="!canSubmit" />
          <div v-if="err" class="muted">{{ err }}</div>
        </div>
      </form>

      <!-- Tenants Table -->
      <div class="card" style="padding:16px;">
        <div style="display:flex;gap:8px;align-items:center;margin-bottom:12px;">
          <InputText v-model="q" placeholder="搜索 code/name" style="flex:1;" />
          <Dropdown v-model="statusFilter" :options="statusOptions" optionLabel="label" optionValue="value" placeholder="全部状态" style="width: 180px;" />
          <Button label="筛选" @click="load" />
        </div>
        <DataTable :value="tenants" dataKey="id" :lazy="true" :paginator="true" :rows="size" :totalRecords="total" @page="onPage" :first="(page-1)*size">
          <Column field="id" header="#" style="width: 60px" />
          <Column field="code" header="Code" />
          <Column field="name" header="名称">
            <template #body="{ data }">
              <div style="display:flex; align-items:center; gap:8px;">
                <InputText v-model="data.editName" placeholder="名称" style="width: 220px;" />
                <Button label="保存" size="small" @click="update(data)" />
              </div>
            </template>
          </Column>
          <Column field="status" header="状态" style="width: 160px;">
            <template #body="{ data }">
              <Dropdown v-model="data.editStatus" :options="statusOptions" optionLabel="label" optionValue="value" style="width:140px;" />
            </template>
          </Column>
          <Column header="操作" style="width: 120px;">
            <template #body="{ data }">
              <Button label="保存" size="small" @click="update(data)" />
            </template>
          </Column>
        </DataTable>
      </div>
    </div>
  </Shell>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import request from '../utils/request'
import Shell from '../components/Shell.vue'

// PrimeVue components
import InputText from 'primevue/inputtext'
import Textarea from 'primevue/textarea'
import Password from 'primevue/password'
import Button from 'primevue/button'
import Dropdown from 'primevue/dropdown'
import DataTable from 'primevue/datatable'
import Column from 'primevue/column'

const form = ref({
  code: '',
  name: '',
  contact_name: '',
  contact_email: '',
  contact_phone: '',
  domain: '',
  description: '',
  admin_username: '',
  admin_email: '',
  admin_password: '',
  admin_password_confirm: ''
})
const err = ref('')

const tenants = ref<any[]>([])
const q = ref('')
const statusFilter = ref<number | ''>('')
const page = ref(1)
const size = ref(10)
const total = ref(0)
const totalPages = computed(() => Math.max(1, Math.ceil(total.value / size.value)))
const statusOptions = [
  { label: '全部状态', value: '' },
  { label: '启用', value: 1 },
  { label: '待审核/禁用', value: 0 }
]

const canSubmit = computed(() => {
  const f = form.value
  return !!(f.code && f.name && f.admin_username && f.admin_password && f.admin_password === f.admin_password_confirm)
})

const load = async () => {
  const params: any = { q: q.value || undefined, page: page.value, size: size.value }
  if (statusFilter.value !== '') params.status_filter = Number(statusFilter.value)
  const { data } = await request.get('/tenants/', { params })
  tenants.value = data.items.map((x: any) => ({ ...x, editName: x.name, editStatus: x.status }))
  total.value = data.total
}

const onPage = async (ev: any) => {
  page.value = Math.floor(ev.first / ev.rows) + 1
  size.value = ev.rows
  await load()
}

const create = async () => {
  if (!canSubmit.value) { err.value = '请填写必填项且两次密码一致'; return }
  err.value = ''
  const payload = { ...form.value }
  delete (payload as any).admin_password_confirm
  await request.post('/tenants/', payload)
  form.value = {
    code: '', name: '', contact_name: '', contact_email: '', contact_phone: '', domain: '', description: '',
    admin_username: '', admin_email: '', admin_password: '', admin_password_confirm: ''
  }
  await load()
}

const update = async (t: any) => {
  await request.put(`/tenants/${t.id}`, { name: t.editName, status: t.editStatus })
  await load()
}

onMounted(load)
</script>
