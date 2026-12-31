<template>
  <div class="management-page">
    <div class="page-topline">
      <p class="meta">
        <Users :size="16" />
        管理教师档案与授课账号，教师账号用于登录教学空间并录入成绩
      </p>
      <button class="btn btn-primary" type="button" @click="openCreate"><Plus :size="16" />新增教师</button>
    </div>

    <section class="filter-bar">
      <div class="filter-field grow">
        <span>搜索教师</span>
        <div class="search-box">
          <Search :size="15" />
          <input v-model="filter.keyword" class="input" placeholder="工号 / 姓名 / 职称 / 用户名" />
        </div>
      </div>
      <label class="filter-field">
        <span>所属专业</span>
        <select v-model="filter.majorId" class="input">
          <option value="">全部专业</option>
          <option v-for="item in options.majors" :key="item.id" :value="item.id">{{ item.name }}</option>
        </select>
      </label>
      <div class="filter-actions">
        <button class="btn btn-ghost btn-sm" type="button" @click="clearFilter"><RefreshCw :size="15" />重置</button>
      </div>
    </section>

    <section class="panel">
      <div class="panel-head">
        <div>
          <div class="panel-title-row">
            <h3 class="panel-title">教师档案</h3>
            <span class="filter-count">共 {{ filteredTeachers.length }} 位教师</span>
          </div>
          <p class="panel-sub">职称、专业归属与授课账号状态集中维护</p>
        </div>
        <button class="icon-button subtle" type="button" title="刷新列表" aria-label="刷新列表" @click="loadTeachers">
          <RefreshCw :size="17" />
        </button>
      </div>

      <div v-if="loading" class="loading-block"><span class="spinner dark"></span>正在加载教师数据…</div>
      <EmptyState v-else-if="!filteredTeachers.length" title="没有符合条件的教师" description="调整筛选条件，或点击“新增教师”录入第一位教师档案。">
        <button class="btn btn-primary btn-sm" type="button" @click="openCreate"><Plus :size="15" />新增教师</button>
      </EmptyState>
      <div v-else class="table-wrap">
        <table class="data-table">
          <thead>
            <tr>
              <th>教师</th>
              <th>工号</th>
              <th>职称</th>
              <th>所属专业</th>
              <th>联系方式</th>
              <th>入职日期</th>
              <th>账号状态</th>
              <th class="center">操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in filteredTeachers" :key="item.id">
              <td>
                <div class="cell-person">
                  <div class="initial-avatar teacher-avatar">{{ (item.realName || '?').slice(0, 1) }}</div>
                  <div>
                    <div class="cell-main">{{ item.realName }}</div>
                    <div class="cell-sub">{{ item.gender }} · {{ item.username }}</div>
                  </div>
                </div>
              </td>
              <td class="strong">{{ item.teacherNo }}</td>
              <td><span class="soft-chip">{{ item.title }}</span></td>
              <td>{{ item.majorName || '—' }}</td>
              <td>
                <div class="cell-main">{{ item.phone || '—' }}</div>
                <div class="cell-sub">{{ item.email || '未填写邮箱' }}</div>
              </td>
              <td>{{ formatDate(item.hireDate) }}</td>
              <td>
                <span class="status-badge" :class="item.enabled ? 'status-green' : 'status-slate'">
                  <span class="status-dot"></span>{{ item.enabled ? '正常' : '已停用' }}
                </span>
              </td>
              <td>
                <div class="table-actions">
                  <button class="icon-button primary" type="button" title="编辑教师" aria-label="编辑教师" @click="openEdit(item)">
                    <Pencil :size="16" />
                  </button>
                  <button class="icon-button" type="button" title="重置密码" aria-label="重置密码" @click="askReset(item)">
                    <RotateCcw :size="16" />
                  </button>
                  <button class="icon-button danger" type="button" title="删除教师" aria-label="删除教师" @click="askDelete(item)">
                    <Trash2 :size="16" />
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <AppModal v-model="formOpen" :title="editing ? '编辑教师信息' : '新增教师'" :subtitle="editing ? '工号不可修改，可调整专业、职称与账号状态' : '新账号将使用工号登录，初始密码为 Grade@123'" :width="620">
      <form class="form-grid" @submit.prevent="saveTeacher">
        <label class="field">
          <span>工号</span>
          <input v-model.trim="form.teacherNo" class="input" :disabled="editing" placeholder="如 T2023001" maxlength="30" required />
        </label>
        <label class="field">
          <span>姓名</span>
          <input v-model.trim="form.realName" class="input" placeholder="请输入教师姓名" maxlength="50" required />
        </label>
        <label class="field">
          <span>性别</span>
          <select v-model="form.gender" class="input" required>
            <option value="男">男</option>
            <option value="女">女</option>
          </select>
        </label>
        <label class="field">
          <span>职称</span>
          <input v-model.trim="form.title" class="input" list="teacher-titles" placeholder="选择或输入职称" maxlength="30" required />
          <datalist id="teacher-titles">
            <option value="教授"></option>
            <option value="副教授"></option>
            <option value="讲师"></option>
            <option value="助教"></option>
          </datalist>
        </label>
        <label class="field">
          <span>所属专业</span>
          <select v-model="form.majorId" class="input" required>
            <option value="" disabled>请选择专业</option>
            <option v-for="item in options.majors" :key="item.id" :value="item.id">{{ item.name }}</option>
          </select>
        </label>
        <label class="field">
          <span>入职日期</span>
          <input v-model="form.hireDate" class="input" type="date" />
        </label>
        <label class="field">
          <span>手机号</span>
          <input v-model.trim="form.phone" class="input" maxlength="30" placeholder="选填" />
        </label>
        <label class="field">
          <span>邮箱</span>
          <input v-model.trim="form.email" class="input" type="email" maxlength="100" placeholder="选填" />
        </label>
        <div v-if="editing" class="span-2 switch-line">
          <div>
            <strong>允许登录系统</strong>
            <p>停用后教师无法登录，但其历史教学班与成绩数据会保留。</p>
          </div>
          <label class="switch">
            <input v-model="form.enabled" type="checkbox" />
            <span></span>
          </label>
        </div>
        <p v-if="!editing" class="inline-note span-2">
          <Info :size="15" />
          创建后将同时生成登录账号，用户名为工号，初始密码 <strong>Grade@123</strong>，首次登录后可在右上角修改密码。
        </p>
        <p v-if="formError" class="form-error span-2">{{ formError }}</p>
      </form>
      <template #footer>
        <button class="btn btn-ghost" type="button" @click="formOpen = false">取消</button>
        <button class="btn btn-primary" type="button" :disabled="saving" @click="saveTeacher">
          <span v-if="saving" class="spinner small"></span>{{ editing ? '保存修改' : '创建教师' }}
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
import { computed, onMounted, reactive, ref } from 'vue'
import { Info, Pencil, Plus, RefreshCw, RotateCcw, Search, Trash2, Users } from 'lucide-vue-next'
import { adminApi } from '../../api'
import { useMeta } from '../../composables/useMeta'
import { useToast } from '../../composables/useToast'
import AppModal from '../../components/AppModal.vue'
import ConfirmDialog from '../../components/ConfirmDialog.vue'
import EmptyState from '../../components/EmptyState.vue'
import { formatDate } from '../../utils/format'

const toast = useToast()
const { options, loadMeta } = useMeta()

const loading = ref(true)
const teachers = ref([])
const filter = reactive({ keyword: '', majorId: '' })

const filteredTeachers = computed(() => {
  const keyword = filter.keyword.trim().toLowerCase()
  return teachers.value.filter((item) => {
    const matchesKeyword =
      !keyword ||
      [item.teacherNo, item.realName, item.title, item.username].some((value) => (value || '').toLowerCase().includes(keyword))
    const matchesMajor = !filter.majorId || item.majorId === Number(filter.majorId)
    return matchesKeyword && matchesMajor
  })
})

const formOpen = ref(false)
const editing = ref(false)
const saving = ref(false)
const formError = ref('')
const editingId = ref(null)
const form = reactive({
  teacherNo: '',
  realName: '',
  gender: '男',
  title: '讲师',
  majorId: '',
  phone: '',
  email: '',
  hireDate: '',
  enabled: true,
})

const dialog = reactive({ open: false, title: '', message: '', confirmText: '确认', danger: true, type: '', row: null })
const dialogLoading = ref(false)

async function loadTeachers() {
  loading.value = true
  try {
    teachers.value = (await adminApi.teachers()) || []
  } catch (error) {
    toast.error(error.message || '教师列表加载失败')
  } finally {
    loading.value = false
  }
}

function clearFilter() {
  Object.assign(filter, { keyword: '', majorId: '' })
}

function resetForm() {
  formError.value = ''
  editingId.value = null
  Object.assign(form, {
    teacherNo: '',
    realName: '',
    gender: '男',
    title: '讲师',
    majorId: '',
    phone: '',
    email: '',
    hireDate: '',
    enabled: true,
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
    teacherNo: item.teacherNo || '',
    realName: item.realName || '',
    gender: item.gender || '男',
    title: item.title || '',
    majorId: item.majorId || '',
    phone: item.phone || '',
    email: item.email || '',
    hireDate: item.hireDate || '',
    enabled: item.enabled !== false,
  })
  formOpen.value = true
}

async function saveTeacher() {
  formError.value = ''
  if (!form.realName) return (formError.value = '请输入教师姓名')
  if (!editing.value && !form.teacherNo) return (formError.value = '请输入工号')
  if (!form.title) return (formError.value = '请输入职称')
  if (!form.majorId) return (formError.value = '请选择所属专业')
  saving.value = true
  try {
    const payload = {
      realName: form.realName,
      gender: form.gender,
      title: form.title,
      majorId: Number(form.majorId),
      phone: form.phone || null,
      email: form.email || null,
      hireDate: form.hireDate || null,
    }
    if (editing.value) {
      await adminApi.updateTeacher(editingId.value, { ...payload, enabled: form.enabled })
      toast.success('教师信息已更新')
    } else {
      await adminApi.createTeacher({ ...payload, teacherNo: form.teacherNo })
      toast.success('教师创建成功，初始密码为 Grade@123')
    }
    formOpen.value = false
    await loadTeachers()
  } catch (error) {
    formError.value = error.message || '保存失败'
  } finally {
    saving.value = false
  }
}

function askDelete(item) {
  Object.assign(dialog, {
    open: true,
    type: 'delete',
    row: item,
    title: '删除教师',
    message: `确定删除教师“${item.realName}（${item.teacherNo}）”吗？已有教学班或成绩记录的教师无法删除，可改为停用账号。`,
    confirmText: '删除',
    danger: true,
  })
}

function askReset(item) {
  Object.assign(dialog, {
    open: true,
    type: 'reset',
    row: item,
    title: '重置登录密码',
    message: `确定将“${item.realName}（${item.teacherNo}）”的密码重置为初始密码 Grade@123 吗？重置后原登录会话将失效。`,
    confirmText: '重置密码',
    danger: false,
  })
}

async function confirmAction() {
  if (!dialog.row) return
  dialogLoading.value = true
  try {
    if (dialog.type === 'delete') {
      await adminApi.deleteTeacher(dialog.row.id)
      toast.success('教师已删除')
    } else {
      await adminApi.resetTeacherPassword(dialog.row.id)
      toast.success('密码已重置为初始密码 Grade@123')
    }
    dialog.open = false
    if (dialog.type === 'delete') await loadTeachers()
  } catch (error) {
    toast.error(error.message || '操作失败')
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
  await loadTeachers()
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

.teacher-avatar {
  color: #8d8d8d;
  background: var(--teal-soft);
}

.switch-line {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  padding: 12px 14px;
  border: 1px solid var(--line);
  border-radius: 12px;
  background: #fcfcfc;
}

.switch-line strong {
  color: var(--ink);
  font-size: 12.5px;
}

.switch-line p {
  margin-top: 2px;
  color: var(--muted);
  font-size: 11px;
}

.switch {
  position: relative;
  flex: 0 0 auto;
  display: inline-block;
  width: 42px;
  height: 24px;
}

.switch input {
  width: 0;
  height: 0;
  opacity: 0;
}

.switch span {
  position: absolute;
  inset: 0;
  border-radius: 99px;
  background: #dddddd;
  transition: 0.2s ease;
}

.switch span::after {
  content: '';
  position: absolute;
  top: 3px;
  left: 3px;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  background: #ffffff;
  box-shadow: 0 2px 5px rgba(23, 23, 23, 0.18);
  transition: 0.2s ease;
}

.switch input:checked + span {
  background: var(--primary);
}

.switch input:checked + span::after {
  transform: translateX(18px);
}
</style>
