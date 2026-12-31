<template>
  <div class="management-page">
    <div class="page-topline">
      <p class="meta">
        <GraduationCap :size="16" />
        维护学生学籍档案与登录账号，新生初始密码统一为 <code>Grade@123</code>
      </p>
      <button class="btn btn-primary" type="button" @click="openCreate">
        <Plus :size="16" />新增学生
      </button>
    </div>

    <section class="filter-bar">
      <div class="filter-field grow">
        <span>搜索学生</span>
        <div class="search-box">
          <Search :size="15" />
          <input v-model="filter.keyword" class="input" placeholder="学号 / 姓名 / 用户名" @keyup.enter="applyFilter" />
        </div>
      </div>
      <label class="filter-field">
        <span>所属专业</span>
        <select v-model="filter.majorId" class="input" @change="onMajorFilterChange">
          <option value="">全部专业</option>
          <option v-for="item in options.majors" :key="item.id" :value="item.id">{{ item.name }}</option>
        </select>
      </label>
      <label class="filter-field">
        <span>行政班级</span>
        <select v-model="filter.classId" class="input" @change="applyFilter">
          <option value="">全部班级</option>
          <option v-for="item in filterClassOptions" :key="item.id" :value="item.id">{{ item.name }}</option>
        </select>
      </label>
      <div class="filter-actions">
        <button class="btn btn-primary btn-sm" type="button" @click="applyFilter"><Search :size="15" />查询</button>
        <button class="btn btn-ghost btn-sm" type="button" @click="resetFilter"><RefreshCw :size="15" />重置</button>
      </div>
    </section>

    <section class="panel">
      <div class="panel-head">
        <div>
          <div class="panel-title-row">
            <h3 class="panel-title">学生档案</h3>
            <span class="filter-count">共 {{ total }} 名学生</span>
          </div>
          <p class="panel-sub">支持按专业和班级筛选，学生账号由学号生成</p>
        </div>
        <div class="panel-actions">
          <button class="icon-button subtle" type="button" title="刷新列表" aria-label="刷新列表" @click="loadStudents">
            <RefreshCw :size="17" />
          </button>
        </div>
      </div>

      <div v-if="loading" class="loading-block"><span class="spinner dark"></span>正在加载学生数据…</div>
      <EmptyState v-else-if="!students.length" title="没有符合条件的学生" description="调整筛选条件，或点击“新增学生”建立第一条学籍档案。">
        <button class="btn btn-primary btn-sm" type="button" @click="openCreate"><Plus :size="15" />新增学生</button>
      </EmptyState>
      <div v-else class="table-wrap">
        <table class="data-table">
          <thead>
            <tr>
              <th>学生</th>
              <th>学号</th>
              <th>专业</th>
              <th>班级</th>
              <th>入学年份</th>
              <th>联系方式</th>
              <th>账号状态</th>
              <th class="center">操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in students" :key="item.id">
              <td>
                <div class="cell-person">
                  <div class="initial-avatar">{{ (item.realName || '?').slice(0, 1) }}</div>
                  <div>
                    <div class="cell-main">{{ item.realName }}</div>
                    <div class="cell-sub">{{ item.gender }} · {{ item.username }}</div>
                  </div>
                </div>
              </td>
              <td class="strong">{{ item.studentNo }}</td>
              <td>
                <div class="cell-main">{{ item.majorName || '—' }}</div>
                <div class="cell-sub">{{ item.gradeYear ? `${item.gradeYear} 级` : '—' }}</div>
              </td>
              <td>{{ item.className || '—' }}</td>
              <td>{{ item.enrollmentYear || '—' }}</td>
              <td>
                <div class="cell-main">{{ item.phone || '—' }}</div>
                <div class="cell-sub">{{ item.email || '未填写邮箱' }}</div>
              </td>
              <td>
                <span class="status-badge" :class="item.enabled ? 'status-green' : 'status-slate'">
                  <span class="status-dot"></span>{{ item.enabled ? '正常' : '已停用' }}
                </span>
              </td>
              <td>
                <div class="table-actions">
                  <button class="icon-button primary" type="button" title="编辑学生" aria-label="编辑学生" @click="openEdit(item)">
                    <Pencil :size="16" />
                  </button>
                  <button class="icon-button" type="button" title="重置密码" aria-label="重置密码" @click="askReset(item)">
                    <RotateCcw :size="16" />
                  </button>
                  <button class="icon-button danger" type="button" title="删除学生" aria-label="删除学生" @click="askDelete(item)">
                    <Trash2 :size="16" />
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <Pagination v-if="!loading" :page="page" :total-pages="totalPages" :total="total" @change="changePage" />
    </section>

    <AppModal v-model="formOpen" :title="editing ? '编辑学生信息' : '新增学生'" :subtitle="editing ? '学号不可修改，可调整班级与账号状态' : '新账号将使用学号登录，初始密码为 Grade@123'" :width="600">
      <form class="form-grid" @submit.prevent="saveStudent">
        <label class="field">
          <span>学号</span>
          <input v-model.trim="form.studentNo" class="input" :disabled="editing" placeholder="如 2024010101" maxlength="30" required />
        </label>
        <label class="field">
          <span>姓名</span>
          <input v-model.trim="form.realName" class="input" placeholder="请输入学生姓名" maxlength="50" required />
        </label>
        <label class="field">
          <span>性别</span>
          <select v-model="form.gender" class="input" required>
            <option value="男">男</option>
            <option value="女">女</option>
          </select>
        </label>
        <label class="field">
          <span>行政班级</span>
          <select v-model="form.classId" class="input" required @change="onClassChange">
            <option value="" disabled>请选择班级</option>
            <option v-for="item in options.classes" :key="item.id" :value="item.id">
              {{ item.name }}（{{ item.majorName }}）
            </option>
          </select>
        </label>
        <label class="field">
          <span>入学年份</span>
          <input v-model.number="form.enrollmentYear" class="input" type="number" min="2000" max="2100" required />
        </label>
        <label class="field">
          <span>手机号</span>
          <input v-model.trim="form.phone" class="input" maxlength="30" placeholder="选填" />
        </label>
        <label class="field span-2">
          <span>邮箱</span>
          <input v-model.trim="form.email" class="input" type="email" maxlength="100" placeholder="选填" />
        </label>
        <div v-if="editing" class="span-2 switch-line">
          <div>
            <strong>允许登录系统</strong>
            <p>停用后该学生将无法登录，但历史成绩与选课记录会保留。</p>
          </div>
          <label class="switch">
            <input v-model="form.enabled" type="checkbox" />
            <span></span>
          </label>
        </div>
        <p v-if="!editing" class="inline-note span-2">
          <Info :size="15" />
          创建后将同时生成登录账号，用户名为学号，初始密码 <strong>Grade@123</strong>，首次登录后可在右上角修改密码。
        </p>
        <p v-if="formError" class="form-error span-2">{{ formError }}</p>
      </form>
      <template #footer>
        <button class="btn btn-ghost" type="button" @click="formOpen = false">取消</button>
        <button class="btn btn-primary" type="button" :disabled="saving" @click="saveStudent">
          <span v-if="saving" class="spinner small"></span>{{ editing ? '保存修改' : '创建学生' }}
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
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { GraduationCap, Info, Pencil, Plus, RefreshCw, RotateCcw, Search, Trash2 } from 'lucide-vue-next'
import { adminApi } from '../../api'
import { useMeta } from '../../composables/useMeta'
import { useToast } from '../../composables/useToast'
import AppModal from '../../components/AppModal.vue'
import ConfirmDialog from '../../components/ConfirmDialog.vue'
import EmptyState from '../../components/EmptyState.vue'
import Pagination from '../../components/Pagination.vue'

const toast = useToast()
const { options, loadMeta } = useMeta()

const loading = ref(true)
const students = ref([])
const total = ref(0)
const page = ref(1)
const size = 10
const totalPages = ref(1)

const filter = reactive({ keyword: '', majorId: '', classId: '' })
const filterClassOptions = computed(() =>
  filter.majorId ? options.value.classes.filter((item) => item.majorId === filter.majorId) : options.value.classes,
)

const formOpen = ref(false)
const editing = ref(false)
const saving = ref(false)
const formError = ref('')
const editingId = ref(null)
const form = reactive({
  studentNo: '',
  realName: '',
  gender: '男',
  classId: '',
  enrollmentYear: new Date().getFullYear(),
  phone: '',
  email: '',
  enabled: true,
})

const dialog = reactive({ open: false, title: '', message: '', confirmText: '确认', danger: true, type: '', row: null })
const dialogLoading = ref(false)

watch(
  () => filter.majorId,
  () => {
    if (filter.classId && !filterClassOptions.value.some((item) => item.id === Number(filter.classId))) {
      filter.classId = ''
    }
  },
)

function cleanParams() {
  return {
    keyword: filter.keyword || undefined,
    majorId: filter.majorId || undefined,
    classId: filter.classId || undefined,
    page: page.value,
    size,
  }
}

async function loadStudents() {
  loading.value = true
  try {
    const data = await adminApi.students(cleanParams())
    students.value = data.items || []
    total.value = data.total || 0
    totalPages.value = data.totalPages || 1
  } catch (error) {
    toast.error(error.message || '学生列表加载失败')
  } finally {
    loading.value = false
  }
}

async function applyFilter() {
  page.value = 1
  await loadStudents()
}

async function resetFilter() {
  Object.assign(filter, { keyword: '', majorId: '', classId: '' })
  page.value = 1
  await loadStudents()
}

function onMajorFilterChange() {
  filter.classId = ''
  applyFilter()
}

async function changePage(next) {
  page.value = next
  await loadStudents()
}

function resetForm() {
  formError.value = ''
  editingId.value = null
  Object.assign(form, {
    studentNo: '',
    realName: '',
    gender: '男',
    classId: '',
    enrollmentYear: new Date().getFullYear(),
    phone: '',
    email: '',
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
    studentNo: item.studentNo || '',
    realName: item.realName || '',
    gender: item.gender || '男',
    classId: item.classId || '',
    enrollmentYear: item.enrollmentYear || new Date().getFullYear(),
    phone: item.phone || '',
    email: item.email || '',
    enabled: item.enabled !== false,
  })
  formOpen.value = true
}

function onClassChange() {
  const selected = options.value.classes.find((item) => item.id === Number(form.classId))
  if (selected?.gradeYear) form.enrollmentYear = selected.gradeYear
}

async function saveStudent() {
  formError.value = ''
  if (!form.realName) return (formError.value = '请输入学生姓名')
  if (!editing.value && !form.studentNo) return (formError.value = '请输入学号')
  if (!form.classId) return (formError.value = '请选择行政班级')
  if (!form.enrollmentYear) return (formError.value = '请输入入学年份')
  saving.value = true
  try {
    const payload = {
      realName: form.realName,
      gender: form.gender,
      classId: Number(form.classId),
      enrollmentYear: Number(form.enrollmentYear),
      phone: form.phone || null,
      email: form.email || null,
    }
    if (editing.value) {
      await adminApi.updateStudent(editingId.value, { ...payload, enabled: form.enabled })
      toast.success('学生信息已更新')
    } else {
      await adminApi.createStudent({ ...payload, studentNo: form.studentNo })
      toast.success('学生创建成功，初始密码为 Grade@123')
    }
    formOpen.value = false
    await loadMeta().catch(() => {})
    await loadStudents()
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
    title: '删除学生',
    message: `确定删除学生“${item.realName}（${item.studentNo}）”吗？已有选课或成绩记录的学生无法删除，建议改为停用账号。`,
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
    message: `确定将“${item.realName}（${item.studentNo}）”的密码重置为初始密码 Grade@123 吗？重置后原登录会话将失效。`,
    confirmText: '重置密码',
    danger: false,
  })
}

async function confirmAction() {
  if (!dialog.row) return
  dialogLoading.value = true
  try {
    if (dialog.type === 'delete') {
      await adminApi.deleteStudent(dialog.row.id)
      toast.success('学生已删除')
      if (students.value.length === 1 && page.value > 1) page.value -= 1
    } else {
      await adminApi.resetStudentPassword(dialog.row.id)
      toast.success('密码已重置为初始密码 Grade@123')
    }
    dialog.open = false
    if (dialog.type === 'delete') await loadStudents()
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
  await loadStudents()
})
</script>

<style scoped>
.management-page {
  display: flex;
  flex-direction: column;
  gap: 0;
}

.page-topline .meta code {
  padding: 2px 6px;
  border-radius: 5px;
  color: #646464;
  background: #f2f2f2;
  font-size: 11px;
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
