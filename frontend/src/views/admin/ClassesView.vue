<template>
  <div class="management-page">
    <div class="page-topline">
      <p class="meta">
        <Building2 :size="16" />
        维护行政班级与班主任归属，班级是学生选课和教学班编排的基本单位
      </p>
      <button class="btn btn-primary" type="button" @click="openCreate"><Plus :size="16" />新增班级</button>
    </div>

    <section class="filter-bar">
      <div class="filter-field grow">
        <span>搜索班级</span>
        <div class="search-box">
          <Search :size="15" />
          <input v-model="filter.keyword" class="input" placeholder="班级代码 / 班级名称" @keyup.enter="loadClasses" />
        </div>
      </div>
      <label class="filter-field">
        <span>所属专业</span>
        <select v-model="filter.majorId" class="input" @change="loadClasses">
          <option value="">全部专业</option>
          <option v-for="item in options.majors" :key="item.id" :value="item.id">{{ item.name }}</option>
        </select>
      </label>
      <div class="filter-actions">
        <button class="btn btn-primary btn-sm" type="button" @click="loadClasses"><Search :size="15" />查询</button>
        <button class="btn btn-ghost btn-sm" type="button" @click="resetFilter"><RefreshCw :size="15" />重置</button>
      </div>
    </section>

    <section class="panel">
      <div class="panel-head">
        <div>
          <div class="panel-title-row">
            <h3 class="panel-title">行政班级</h3>
            <span class="filter-count">共 {{ classes.length }} 个班级</span>
          </div>
          <p class="panel-sub">班级信息按年级与专业统一管理</p>
        </div>
        <button class="icon-button subtle" type="button" title="刷新列表" aria-label="刷新列表" @click="loadClasses">
          <RefreshCw :size="17" />
        </button>
      </div>

      <div v-if="loading" class="loading-block"><span class="spinner dark"></span>正在加载班级数据…</div>
      <EmptyState v-else-if="!classes.length" title="没有符合条件的班级" description="调整筛选条件，或点击“新增班级”建立班级档案。">
        <button class="btn btn-primary btn-sm" type="button" @click="openCreate"><Plus :size="15" />新增班级</button>
      </EmptyState>
      <div v-else class="table-wrap">
        <table class="data-table">
          <thead>
            <tr>
              <th>班级</th>
              <th>班级代码</th>
              <th>所属专业</th>
              <th>年级</th>
              <th>班主任</th>
              <th class="numeric">学生人数</th>
              <th class="center">操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in classes" :key="item.id">
              <td>
                <div class="cell-main">{{ item.name }}</div>
                <div class="cell-sub">{{ item.gradeYear }} 级 · {{ item.majorName }}</div>
              </td>
              <td class="strong">{{ item.code }}</td>
              <td>{{ item.majorName || '—' }}</td>
              <td>{{ item.gradeYear }} 级</td>
              <td>
                <template v-if="item.advisorName">
                  <div class="cell-person compact">
                    <div class="initial-avatar tiny">{{ item.advisorName.slice(0, 1) }}</div>
                    <span>{{ item.advisorName }}</span>
                  </div>
                </template>
                <span v-else class="text-muted">未指定</span>
              </td>
              <td class="numeric strong">{{ formatNumber(item.studentCount) }}</td>
              <td>
                <div class="table-actions">
                  <button class="icon-button primary" type="button" title="编辑班级" aria-label="编辑班级" @click="openEdit(item)">
                    <Pencil :size="16" />
                  </button>
                  <button class="icon-button danger" type="button" title="删除班级" aria-label="删除班级" @click="askDelete(item)">
                    <Trash2 :size="16" />
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <AppModal v-model="formOpen" :title="editing ? '编辑班级' : '新增班级'" subtitle="班级代码应保持全校唯一" :width="560">
      <form class="form-grid" @submit.prevent="saveClass">
        <label class="field">
          <span>班级代码</span>
          <input v-model.trim="form.code" class="input" placeholder="如 CS202401" maxlength="30" required />
        </label>
        <label class="field">
          <span>班级名称</span>
          <input v-model.trim="form.name" class="input" placeholder="如 计算机 2024-1 班" maxlength="80" required />
        </label>
        <label class="field">
          <span>所属专业</span>
          <select v-model="form.majorId" class="input" required>
            <option value="" disabled>请选择专业</option>
            <option v-for="item in options.majors" :key="item.id" :value="item.id">{{ item.name }}</option>
          </select>
        </label>
        <label class="field">
          <span>年级</span>
          <input v-model.number="form.gradeYear" class="input" type="number" min="2000" max="2100" required />
        </label>
        <label class="field span-2">
          <span>班主任（选填）</span>
          <select v-model="form.advisorId" class="input">
            <option value="">暂不指定</option>
            <option v-for="item in options.teachers" :key="item.id" :value="item.id">
              {{ item.name }} · {{ item.title }}
            </option>
          </select>
        </label>
        <p v-if="formError" class="form-error span-2">{{ formError }}</p>
      </form>
      <template #footer>
        <button class="btn btn-ghost" type="button" @click="formOpen = false">取消</button>
        <button class="btn btn-primary" type="button" :disabled="saving" @click="saveClass">
          <span v-if="saving" class="spinner small"></span>{{ editing ? '保存修改' : '创建班级' }}
        </button>
      </template>
    </AppModal>

    <ConfirmDialog
      v-model="dialog.open"
      :title="dialog.title"
      :message="dialog.message"
      :confirm-text="dialog.confirmText"
      :danger="dialog.danger"
      :loading="dialogLoading"
      @confirm="confirmAction"
    />
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { Building2, Pencil, Plus, RefreshCw, Search, Trash2 } from 'lucide-vue-next'
import { adminApi } from '../../api'
import { useMeta } from '../../composables/useMeta'
import { useToast } from '../../composables/useToast'
import AppModal from '../../components/AppModal.vue'
import ConfirmDialog from '../../components/ConfirmDialog.vue'
import EmptyState from '../../components/EmptyState.vue'
import { formatNumber } from '../../utils/format'

const toast = useToast()
const { options, loadMeta } = useMeta()

const loading = ref(true)
const classes = ref([])
const filter = reactive({ keyword: '', majorId: '' })

const formOpen = ref(false)
const editing = ref(false)
const saving = ref(false)
const formError = ref('')
const editingId = ref(null)
const form = reactive({
  code: '',
  name: '',
  majorId: '',
  gradeYear: new Date().getFullYear(),
  advisorId: '',
})

const dialog = reactive({ open: false, title: '', message: '', confirmText: '删除', danger: true, row: null })
const dialogLoading = ref(false)

async function loadClasses() {
  loading.value = true
  try {
    classes.value =
      (await adminApi.classes({
        keyword: filter.keyword || undefined,
        majorId: filter.majorId || undefined,
      })) || []
  } catch (error) {
    toast.error(error.message || '班级列表加载失败')
  } finally {
    loading.value = false
  }
}

function resetFilter() {
  Object.assign(filter, { keyword: '', majorId: '' })
  loadClasses()
}

function resetForm() {
  formError.value = ''
  editingId.value = null
  Object.assign(form, {
    code: '',
    name: '',
    majorId: '',
    gradeYear: new Date().getFullYear(),
    advisorId: '',
  })
}

function openCreate() {
  editing.value = false
  resetForm()
  formOpen.value = true
}

function openEdit(item) {
  editing.value = true
  resetForm()
  editingId.value = item.id
  Object.assign(form, {
    code: item.code || '',
    name: item.name || '',
    majorId: item.majorId || '',
    gradeYear: item.gradeYear || new Date().getFullYear(),
    advisorId: item.advisorId || '',
  })
  formOpen.value = true
}

async function saveClass() {
  formError.value = ''
  if (!form.code || !form.name) return (formError.value = '请填写班级代码和班级名称')
  if (!form.majorId) return (formError.value = '请选择所属专业')
  if (!form.gradeYear) return (formError.value = '请输入年级')
  saving.value = true
  try {
    const payload = {
      code: form.code,
      name: form.name,
      majorId: Number(form.majorId),
      gradeYear: Number(form.gradeYear),
      advisorId: form.advisorId ? Number(form.advisorId) : null,
    }
    if (editing.value) {
      await adminApi.updateClass(editingId.value, payload)
      toast.success('班级信息已更新')
    } else {
      await adminApi.createClass(payload)
      toast.success('班级创建成功')
    }
    formOpen.value = false
    await Promise.all([loadClasses(), loadMeta()])
  } catch (error) {
    formError.value = error.message || '保存失败'
  } finally {
    saving.value = false
  }
}

function askDelete(item) {
  Object.assign(dialog, {
    open: true,
    row: item,
    title: '删除班级',
    message: `确定删除班级“${item.name}”吗？该班级目前有 ${item.studentCount} 名学生，存在学生或教学班关联时系统会阻止删除。`,
  })
}

async function confirmAction() {
  if (!dialog.row) return
  dialogLoading.value = true
  try {
    await adminApi.deleteClass(dialog.row.id)
    toast.success('班级已删除')
    dialog.open = false
    await Promise.all([loadClasses(), loadMeta()])
  } catch (error) {
    toast.error(error.message || '删除失败')
  } finally {
    dialogLoading.value = false
  }
}

onMounted(async () => {
  try {
    await loadMeta()
  } catch (error) {
    toast.error(error.message || '基础选项加载失败')
  }
  await loadClasses()
})
</script>

<style scoped>
.management-page {
  display: flex;
  flex-direction: column;
}

.page-topline .meta {
  color: var(--muted);
}

.cell-person.compact {
  gap: 7px;
  font-size: 12px;
}

.initial-avatar.tiny {
  width: 26px;
  height: 26px;
  border-radius: 9px;
  font-size: 10px;
}
</style>
