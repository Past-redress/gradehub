<template>
  <div class="major-page">
    <div class="page-topline">
      <p class="meta">
        <School :size="16" />
        维护学院专业设置与培养层次，专业为班级、教师与学生的归属基础
      </p>
      <button class="btn btn-primary" type="button" @click="openCreate"><Plus :size="16" />新增专业</button>
    </div>

    <div class="stats-grid three">
      <StatCard label="在册专业" :value="formatNumber(majors.length)" hint="覆盖学院本科专业" :icon="School" tone="blue" />
      <StatCard label="班级总数" :value="formatNumber(totals.classes)" hint="归属各专业的行政班" :icon="Building2" tone="violet" />
      <StatCard label="学生总数" :value="formatNumber(totals.students)" hint="全部专业在册学生" :icon="GraduationCap" tone="teal" />
    </div>

    <section class="filter-bar">
      <div class="filter-field grow">
        <span>搜索专业</span>
        <div class="search-box">
          <Search :size="15" />
          <input v-model="keyword" class="input" placeholder="专业代码 / 名称 / 学院 / 授予学位" />
        </div>
      </div>
      <div class="filter-actions">
        <button class="btn btn-ghost btn-sm" type="button" @click="keyword = ''"><RefreshCw :size="15" />重置</button>
      </div>
    </section>

    <div v-if="loading" class="loading-block"><span class="spinner dark"></span>正在加载专业数据…</div>

    <EmptyState v-else-if="!filtered.length" title="没有符合条件的专业" description="调整搜索条件，或点击“新增专业”建立专业档案。">
      <button class="btn btn-primary btn-sm" type="button" @click="openCreate"><Plus :size="15" />新增专业</button>
    </EmptyState>

    <div v-else class="major-grid">
      <article v-for="item in filtered" :key="item.id" class="major-card">
        <div class="major-top">
          <div class="major-icon"><School :size="22" :stroke-width="1.8" /></div>
          <div class="major-actions">
            <button class="icon-button primary" type="button" title="编辑专业" aria-label="编辑专业" @click="openEdit(item)">
              <Pencil :size="16" />
            </button>
            <button class="icon-button danger" type="button" title="删除专业" aria-label="删除专业" @click="askDelete(item)">
              <Trash2 :size="16" />
            </button>
          </div>
        </div>
        <div class="major-code">{{ item.code }}</div>
        <h3>{{ item.name }}</h3>
        <p class="major-college">{{ item.college }} · {{ item.degree }} · {{ item.duration }} 年制</p>
        <p class="major-desc">{{ item.description || '暂无专业简介' }}</p>
        <div class="major-stats">
          <div>
            <strong>{{ formatNumber(item.classCount) }}</strong>
            <span>行政班级</span>
          </div>
          <div>
            <strong>{{ formatNumber(item.studentCount) }}</strong>
            <span>在册学生</span>
          </div>
        </div>
      </article>
    </div>

    <AppModal v-model="formOpen" :title="editing ? '编辑专业' : '新增专业'" subtitle="专业代码与名称用于各类档案的归属展示" :width="620">
      <form class="form-grid" @submit.prevent="saveMajor">
        <label class="field">
          <span>专业代码</span>
          <input v-model.trim="form.code" class="input" placeholder="如 080901" maxlength="20" required />
        </label>
        <label class="field">
          <span>专业名称</span>
          <input v-model.trim="form.name" class="input" placeholder="如 计算机科学与技术" maxlength="80" required />
        </label>
        <label class="field">
          <span>所属学院</span>
          <input v-model.trim="form.college" class="input" placeholder="如 信息工程学院" maxlength="100" required />
        </label>
        <label class="field">
          <span>授予学位</span>
          <input v-model.trim="form.degree" class="input" list="degree-list" placeholder="如 工学学士" maxlength="30" required />
          <datalist id="degree-list">
            <option value="工学学士"></option>
            <option value="理学学士"></option>
            <option value="管理学学士"></option>
            <option value="文学学士"></option>
            <option value="经济学学士"></option>
          </datalist>
        </label>
        <label class="field">
          <span>学制（年）</span>
          <input v-model.number="form.duration" class="input" type="number" min="2" max="8" required />
        </label>
        <label class="field span-2">
          <span>专业简介</span>
          <textarea v-model.trim="form.description" class="input" rows="3" maxlength="500" placeholder="简要描述培养目标与专业特色，选填"></textarea>
        </label>
        <p v-if="formError" class="form-error span-2">{{ formError }}</p>
      </form>
      <template #footer>
        <button class="btn btn-ghost" type="button" @click="formOpen = false">取消</button>
        <button class="btn btn-primary" type="button" :disabled="saving" @click="saveMajor">
          <span v-if="saving" class="spinner small"></span>{{ editing ? '保存修改' : '创建专业' }}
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
import { Building2, GraduationCap, Pencil, Plus, RefreshCw, School, Search, Trash2 } from 'lucide-vue-next'
import { adminApi } from '../../api'
import { useToast } from '../../composables/useToast'
import AppModal from '../../components/AppModal.vue'
import ConfirmDialog from '../../components/ConfirmDialog.vue'
import EmptyState from '../../components/EmptyState.vue'
import StatCard from '../../components/StatCard.vue'
import { formatNumber } from '../../utils/format'

const toast = useToast()
const loading = ref(true)
const majors = ref([])
const keyword = ref('')

const totals = computed(() => ({
  classes: majors.value.reduce((sum, item) => sum + Number(item.classCount || 0), 0),
  students: majors.value.reduce((sum, item) => sum + Number(item.studentCount || 0), 0),
}))

const filtered = computed(() => {
  const text = keyword.value.trim().toLowerCase()
  if (!text) return majors.value
  return majors.value.filter((item) =>
    [item.code, item.name, item.college, item.degree].some((value) => (value || '').toLowerCase().includes(text)),
  )
})

const formOpen = ref(false)
const editing = ref(false)
const saving = ref(false)
const formError = ref('')
const editingId = ref(null)
const form = reactive({ code: '', name: '', college: '', degree: '工学学士', duration: 4, description: '' })

const dialog = reactive({ open: false, title: '', message: '', confirmText: '删除', danger: true, row: null })
const dialogLoading = ref(false)

async function loadMajors() {
  loading.value = true
  try {
    majors.value = (await adminApi.majors()) || []
  } catch (error) {
    toast.error(error.message || '专业列表加载失败')
  } finally {
    loading.value = false
  }
}

function resetForm() {
  formError.value = ''
  editingId.value = null
  Object.assign(form, { code: '', name: '', college: '', degree: '工学学士', duration: 4, description: '' })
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
    college: item.college,
    degree: item.degree,
    duration: item.duration,
    description: item.description || '',
  })
  formOpen.value = true
}

async function saveMajor() {
  formError.value = ''
  if (!form.code || !form.name || !form.college || !form.degree) {
    formError.value = '请完整填写专业代码、名称、学院与授予学位'
    return
  }
  saving.value = true
  try {
    const payload = {
      code: form.code,
      name: form.name,
      college: form.college,
      degree: form.degree,
      duration: Number(form.duration),
      description: form.description || null,
    }
    if (editing.value) {
      await adminApi.updateMajor(editingId.value, payload)
      toast.success('专业信息已更新')
    } else {
      await adminApi.createMajor(payload)
      toast.success('专业创建成功')
    }
    formOpen.value = false
    await loadMajors()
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
    title: '删除专业',
    message: `确定删除专业“${item.name}”吗？该专业下仍有 ${item.classCount} 个班级、${item.studentCount} 名学生，存在关联数据时系统会阻止删除。`,
  })
}

async function confirmAction() {
  if (!dialog.row) return
  dialogLoading.value = true
  try {
    await adminApi.deleteMajor(dialog.row.id)
    toast.success('专业已删除')
    dialog.open = false
    await loadMajors()
  } catch (error) {
    toast.error(error.message || '删除失败')
  } finally {
    dialogLoading.value = false
  }
}

onMounted(loadMajors)
</script>

<style scoped>
.major-page {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.major-page .page-topline {
  margin-bottom: 0;
}

.major-page .filter-bar {
  margin-bottom: 0;
}

.major-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 18px;
}

.major-card {
  position: relative;
  padding: 20px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: #ffffff;
  box-shadow: var(--shadow-sm);
  transition: 0.2s ease;
}

.major-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}

.major-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  margin-bottom: 15px;
}

.major-icon {
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  border-radius: 14px;
  color: var(--primary);
  background: var(--primary-soft);
}

.major-actions {
  display: flex;
  align-items: center;
  gap: 2px;
}

.major-code {
  color: var(--primary);
  font-size: 10.5px;
  font-weight: 700;
  letter-spacing: 0.08em;
}

.major-card h3 {
  margin-top: 4px;
  color: var(--ink);
  font-size: 16px;
  letter-spacing: -0.01em;
}

.major-college {
  margin-top: 6px;
  color: var(--muted);
  font-size: 11px;
}

.major-desc {
  display: -webkit-box;
  height: 39px;
  margin-top: 11px;
  overflow: hidden;
  color: #717171;
  font-size: 11.5px;
  line-height: 1.7;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.major-stats {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  margin-top: 16px;
  padding-top: 14px;
  border-top: 1px solid #f2f2f2;
}

.major-stats div {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.major-stats strong {
  color: var(--ink);
  font-size: 18px;
  line-height: 1.2;
}

.major-stats span {
  color: var(--muted);
  font-size: 10px;
}

@media (max-width: 1150px) {
  .major-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 720px) {
  .major-grid {
    grid-template-columns: 1fr;
  }

  .major-page > .stats-grid {
    grid-template-columns: 1fr;
  }
}
</style>
