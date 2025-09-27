<template>
  <Shell>
    <div class="card" style="padding:16px;">
      <div style="display:flex;align-items:center;gap:8px;margin-bottom:12px;">
        <div class="title" style="flex:1;">知识库</div>
        <Button label="重建索引" icon="pi pi-refresh" class="p-button-outlined" @click="reindex" />
      </div>
      <div style="display:flex;gap:16px;">
        <form @submit.prevent="create" style="width:420px;border:1px solid var(--border);border-radius:10px;padding:12px;background:#0f1320;">
          <div class="title" style="font-size:16px;">新增文档</div>
          <InputText class="w-full" v-model="title" placeholder="标题" style="width:100%;margin:8px 0;" />
          <Textarea class="w-full" v-model="content" placeholder="内容" rows="8" style="width:100%;" />
          <div style="margin-top:8px;display:flex;gap:8px;">
            <Button label="保存" icon="pi pi-save" type="submit" />
            <Button label="批量示例" icon="pi pi-list" type="button" class="p-button-outlined" @click="batchAdd" />
          </div>
        </form>
        <div style="flex:1;overflow:auto;">
          <div style="display:flex;gap:8px;margin-bottom:8px;">
            <InputText v-model="q" placeholder="搜索" style="flex:1;" />
            <Button label="搜索" icon="pi pi-search" @click="load" />
          </div>
          <div style="margin-bottom:12px;display:flex;gap:12px;align-items:center;">
            <FileUpload mode="advanced" :auto="false" :showUploadButton="true" :showCancelButton="true"
                        customUpload @uploader="onUpload" chooseLabel="选择文件" uploadLabel="上传" cancelLabel="取消"
                        name="file" :multiple="false" :maxFileSize="10485760" />
          </div>
          <div v-for="d in docs" :key="d.id" style="border:1px solid var(--border);border-radius:10px;padding:12px;margin-bottom:10px;background:#0f1320;">
            <div v-if="editId!==d.id">
              <div style="display:flex;align-items:center;gap:8px;">
                <strong style="flex:1;">{{ d.title }}</strong>
                <Button label="编辑" icon="pi pi-pencil" class="p-button-outlined" @click="startEdit(d)" />
                <Button label="删除" icon="pi pi-trash" class="p-button-outlined" @click="remove(d.id)" />
              </div>
              <div class="muted" style="white-space:pre-wrap;">{{ d.content }}</div>
            </div>
            <div v-else>
              <InputText v-model="editTitle" style="width:100%;margin-bottom:8px;" />
              <Textarea v-model="editContent" rows="6" style="width:100%;"></Textarea>
              <div style="margin-top:8px;display:flex;gap:8px;">
                <Button label="保存" icon="pi pi-check" @click="saveEdit(d.id)" />
                <Button label="取消" icon="pi pi-times" class="p-button-outlined" @click="cancelEdit" />
              </div>
            </div>
          </div>
          <div style="display:flex;justify-content:center;gap:8px;align-items:center;margin:12px 0;">
            <Button label="上一页" class="p-button-outlined" @click="prev" :disabled="page===1" />
            <span>第 {{ page }} / {{ totalPages }} 页</span>
            <Button label="下一页" class="p-button-outlined" @click="next" :disabled="page>=totalPages" />
          </div>
        </div>
      </div>
    </div>
  </Shell>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import request from '../utils/request'
import Shell from '../components/Shell.vue'
import Button from 'primevue/button'
import InputText from 'primevue/inputtext'
import Textarea from 'primevue/textarea'
import FileUpload from 'primevue/fileupload'

const title = ref('')
const content = ref('')
const docs = ref<any[]>([])
const q = ref('')
const page = ref(1)
const size = ref(10)
const total = ref(0)
const totalPages = computed(() => Math.max(1, Math.ceil(total.value / size.value)))
const file = ref<File | null>(null)

const load = async () => {
  const { data } = await request.get('/knowledge/docs/page', { params: { q: q.value || undefined, page: page.value, size: size.value } })
  docs.value = data.items
  total.value = data.total
}

const create = async () => {
  if (!title.value || !content.value) return
  await request.post('/knowledge/docs', { title: title.value, content: content.value })
  title.value = ''
  content.value = ''
  await load()
}

const reindex = async () => {
  await request.post('/knowledge/reindex')
  await load()
}

const batchAdd = async () => {
  await request.post('/knowledge/docs/batch', [
    { title: '常见问题', content: '如何修改密码？如何联系客服？' },
    { title: '配送说明', content: '全国包邮，部分地区需要额外时间。' }
  ])
  await load()
}

const remove = async (id: number) => {
  await request.delete(`/knowledge/docs/${id}`)
  await load()
}

const onUpload = async (e: any) => {
  try {
    const f: File | undefined = e?.files?.[0]
    if (!f) return
    const form = new FormData()
    form.append('file', f)
    await request.post('/knowledge/upload', form, { headers: { 'Content-Type': 'multipart/form-data' } })
    if (e?.options?.clear) e.options.clear()
    await load()
  } catch (err) {
    // eslint-disable-next-line no-console
    if (import.meta.env.DEV) console.error('upload failed', err)
  }
}

const prev = async () => { if (page.value > 1) { page.value--; await load() } }
const next = async () => { if (page.value < totalPages.value) { page.value++; await load() } }

const editId = ref<number | null>(null)
const editTitle = ref('')
const editContent = ref('')
const startEdit = (d: any) => {
  editId.value = d.id
  editTitle.value = d.title
  editContent.value = d.content
}
const cancelEdit = () => { editId.value = null }
const saveEdit = async (id: number) => {
  await request.put(`/knowledge/docs/${id}`, { title: editTitle.value, content: editContent.value })
  editId.value = null
  await load()
}

onMounted(load)
</script>
