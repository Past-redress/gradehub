<template>
  <div class="management-page">
    <div class="page-topline">
      <p class="meta">
        <BookOpen :size="16" />
        维护课程库与学分学时，教学班只能从已建课程中选择开课对象
      </p>
      <button class="btn btn-primary" type="button" @click="openCreate"><Plus :size="16" />新增课程</button>
    </div>

    <section class="filter-bar">
      <div class="filter-field grow">
        <span>搜索课程</span>
        <div class="search-box">
          <Search :size="15" />
          <input v-model="filter.keyword" class="input" placeholder="课程代码 / 课程名称 / 开课学院" />
        </div>
      </div>
      <label class="filter-field">
        <span>课程性质</span>
        <select v-model="filter.category" class="input">
          <option value="">全部性质</option>
          <option value="必修">必修</option>
          <option value="选修">选修</option>
          <option value="实践">实践</option>
        </select>
      </label>
      <div class="filter-actions">
        <button class="btn btn-ghost btn-sm" type="button" @click="resetFilter"><RefreshCw :size="15" />重置</button>
      </div>
    </section>

    <section class="panel">
      <div class="panel-head">
        <div>
          <div class="panel-title-row">
            <h3 class="panel-title">课程库</h3>
            <span class="filter-count">共 {{ filteredCourses.length }} 门课程</span>
          </div>
          <p class="panel-sub">必修、选修与实践课程分类维护，支撑专业培养方案</p>
        </div>
        <button class="icon-button subtle" type="button" title="刷新列表" aria-label="刷新列表" @click="loadCourses">
          <RefreshCw :size="17" />
        </button>
      </div>

      <div v-if="loading" class="loading-block"><span class="spinner dark"></span>正在加载课程数据…</div>
      <EmptyState v-else-if="!filteredCourses.length" title="没有符合条件的课程" description="调整筛选条件，或点击“新增课程”建立第一门课程。">
        <button class="btn btn-primary btn-sm" type="button" @click="openCreate"><Plus :size="15" />新增课程</button>
      </EmptyState>
      <div v-else class="table-wrap">
        <table class="data-table">
          <thead>
            <tr>
              <th>课程</th>
              <th>课程性质</th>
              <th class="numeric">学分</th>
              <th class="numeric">学时</th>
              <th>开课学院</th>
              <th>课程简介</th>
              <th class="center">操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in filteredCourses" :key="item.id">
              <td>
                <div class="cell-main">{{ item.name }}</div>
                <div class="cell-sub">{{ item.code }}</div>
              </td>
              <td>
                <span class="soft-chip" :class="CATEGORY_TONES[item.category] || ''">{{ item.category }}</span>
              </td>
              <td class="numeric strong">{{ formatNumber(item.credits, 1) }}</td>
              <td class="numeric">{{ formatNumber(item.hours) }}</td>
              <td>{{ item.college }}</td>
              <td class="desc-cell">{{ item.description || '—' }}</td>
              <td>
                <div class="table-actions">
                  <button class="icon-button primary" type="button" title="编辑课程" aria-label="编辑课程" @click="openEdit(item)">
                    <Pencil :size="16" />
                  </button>
                  <button class="icon-button danger" type="button" title="删除课程" aria-label="删除课程" @click="askDelete(item)">
                    <Trash2 :size="16" />
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <AppModal v-model="formOpen" :title="editing ? '编辑课程' : '新增课程'" subtitle="课程代码与名称将用于教学班和成绩单显示" :width="620">
      <form class="form-grid" @submit.prevent="saveCourse">
        <label class="field">
          <span>课程代码</span>
          <input v-model.trim="form.code" class="input" placeholder="如 CS101" maxlength="30" required />
        </label>
        <label class="field">
          <span>课程名称</span>
          <input v-model.trim="form.name" class="input" placeholder="如 程序设计基础" maxlength="100" required />
        </label>
        <label class="field">
          <span>课程性质</span>
          <select v-model="form.category" class="input" required>
            <option value="必修">必修</option>
            <option value="选修">选修</option>
            <option value="实践">实践</option>
          </select>
        </label>
        <label class="field">
          <span>学分</span>
          <input v-model.number="form.credits" class="input" type="number" min="0.5" max="10" step="0.5" required />
        </label>
        <label class="field">
          <span>学时</span>
          <input v-model.number="form.hours" class="input" type="number" min="8" max="200" required />
        </label>
        <label class="field">
          <span>开课学院</span>
          <input v-model.trim="form.college" class="input" placeholder="如 信息工程学院" maxlength="100" required />
        </label>
        <label class="field span-2">
          <span>课程简介</span>
          <textarea v-model.trim="form.description" class="input" rows="3" maxlength="500" placeholder="简要说明课程内容与学习目标，选填"></textarea>
        </label>
        <p v-if="formError" class="form-error span-2">{{ formError }}</p>
      </form>
      <template #footer>
        <button class="btn btn-ghost" type="button" @click="formOpen = false">取消</button>
        <button class="btn btn-primary" type="button" :disabled="saving" @click="saveCourse">
          <span v-if="saving" class="spinner small"></span>{{ editing ? '保存修改' : '创建课程' }}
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
import { BookOpen, Pencil, Plus, RefreshCw, Search, Trash2 } from 'lucide-vue-next'
import { adminApi } from '../../api'
import { useToast } from '../../composables/useToast'
import AppModal from '../../components/AppModal.vue'
import ConfirmDialog from '../../components/ConfirmDialog.vue'
import EmptyState from '../../components/EmptyState.vue'
import { CATEGORY_TONES } from '../../utils/constants'
import { formatNumber } from '../../utils/format'

const toast = useToast()
const loading = ref(true)
const courses = ref([])
const filter = reactive({ keyword: '', category: '' })

const filteredCourses = computed(() => {
  const text = filter.keyword.trim().toLowerCase()
  return courses.value.filter((item) => {
    const matchesKeyword =
      !text || [item.code, item.name, item.college].some((value) => (value || '').toLowerCase().includes(text))
    const matchesCategory = !filter.category || item.category === filter.category
    return matchesKeyword && matchesCategory
  })
})

const formOpen = ref(false)
const editing = ref(false)
const saving = ref(false)
const formError = ref('')
const editingId = ref(null)
const form = reactive({ code: '', name: '', category: '必修', credits: 3, hours: 48, college: '', description: '' })

const dialog = reactive({ open: false, title: '', message: '', confirmText: '删除', danger: true, row: null })
const dialogLoading = ref(false)

async function loadCourses() {
  loading.value = true
  try {
    courses.value = (await adminApi.courses()) || []
  } catch (error) {
    toast.error(error.message || '课程列表加载失败')
  } finally {
    loading.value = false
  }
}

function resetFilter() {
  Object.assign(filter, { keyword: '', category: '' })
}

function resetForm() {
  formError.value = ''
  editingId.value = null
  Object.assign(form, { code: '', name: '', category: '必修', credits: 3, hours: 48, college: '', description: '' })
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
    code: item.code,
    name: item.name,
    category: item.category || '必修',
    credits: Number(item.credits),
    hours: item.hours,
    college: item.college,
    description: item.description || '',
  })
  formOpen.value = true
}

async function saveCourse() {
  formError.value = ''
  if (!form.code || !form.name || !form.college) return (formError.value = '请完整填写课程代码、名称与开课学院')
  if (!form.credits || !form.hours) return (formError.value = '请填写学分与学时')
  saving.value = true
  try {
    const payload = {
      code: form.code,
      name: form.name,
      category: form.category,
      credits: Number(form.credits),
      hours: Number(form.hours),
      college: form.college,
      description: form.description || null,
    }
    if (editing.value) {
      await adminApi.updateCourse(editingId.value, payload)
      toast.success('课程信息已更新')
    } else {
      await adminApi.createCourse(payload)
      toast.success('课程创建成功')
    }
    formOpen.value = false
    await loadCourses()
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
    title: '删除课程',
    message: `确定删除课程“${item.name}（${item.code}）”吗？若该课程已被教学班引用，系统会阻止删除。`,
  })
}

async function confirmAction() {
  if (!dialog.row) return
  dialogLoading.value = true
  try {
    await adminApi.deleteCourse(dialog.row.id)
    toast.success('课程已删除')
    dialog.open = false
    await loadCourses()
  } catch (error) {
    toast.error(error.message || '删除失败')
  } finally {
    dialogLoading.value = false
  }
}

onMounted(loadCourses)
</script>

<style scoped>
.management-page {
  display: flex;
  flex-direction: column;
}

.page-topline .meta {
  color: var(--muted);
}

.desc-cell {
  max-width: 260px;
  overflow: hidden;
  color: var(--muted);
  font-size: 11.5px;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
