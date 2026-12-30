<template>
  <div class="management-page">
    <div class="page-topline">
      <p class="meta">
        <Layers :size="16" />
        编排教学班、同步班级名单并掌控成绩录入与发布流程
      </p>
      <button class="btn btn-primary" type="button" @click="openCreate"><Plus :size="16" />新增教学班</button>
    </div>

    <section class="workflow-overview">
      <div class="flow-cell">
        <span class="flow-dot total"></span>
        <div>
          <small>当前筛选</small>
          <strong>{{ offerings.length }}</strong>
          <em>个教学班</em>
        </div>
      </div>
      <div class="flow-cell">
        <span class="flow-dot draft"></span>
        <div>
          <small>成绩录入中</small>
          <strong>{{ statusCounts.DRAFT }}</strong>
          <em>草稿</em>
        </div>
      </div>
      <div class="flow-cell">
        <span class="flow-dot submitted"></span>
        <div>
          <small>等待审核发布</small>
          <strong>{{ statusCounts.SUBMITTED }}</strong>
          <em>已提交</em>
        </div>
      </div>
      <div class="flow-cell">
        <span class="flow-dot published"></span>
        <div>
          <small>成绩已生效</small>
          <strong>{{ statusCounts.PUBLISHED }}</strong>
          <em>已发布</em>
        </div>
      </div>
    </section>

    <section class="filter-bar">
      <div class="filter-field grow">
        <span>搜索教学班</span>
        <div class="search-box">
          <Search :size="15" />
          <input v-model="filter.keyword" class="input" placeholder="课程 / 教师 / 班级" @keyup.enter="loadOfferings" />
        </div>
      </div>
      <label class="filter-field">
        <span>学期</span>
        <select v-model="filter.semester" class="input" @change="loadOfferings">
          <option value="">全部学期</option>
          <option v-for="semester in options.semesters" :key="semester" :value="semester">{{ semesterLabel(semester) }}</option>
        </select>
      </label>
      <label class="filter-field">
        <span>授课教师</span>
        <select v-model="filter.teacherId" class="input" @change="loadOfferings">
          <option value="">全部教师</option>
          <option v-for="teacher in options.teachers" :key="teacher.id" :value="teacher.id">{{ teacher.name }}</option>
        </select>
      </label>
      <label class="filter-field">
        <span>所属专业</span>
        <select v-model="filter.majorId" class="input" @change="loadOfferings">
          <option value="">全部专业</option>
          <option v-for="major in options.majors" :key="major.id" :value="major.id">{{ major.name }}</option>
        </select>
      </label>
      <label class="filter-field">
        <span>成绩状态</span>
        <select v-model="filter.gradeStatus" class="input" @change="loadOfferings">
          <option value="">全部状态</option>
          <option value="DRAFT">草稿</option>
          <option value="SUBMITTED">待审核</option>
          <option value="PUBLISHED">已发布</option>
        </select>
      </label>
      <div class="filter-actions">
        <button class="btn btn-primary btn-sm" type="button" @click="loadOfferings"><Search :size="15" />查询</button>
        <button class="btn btn-ghost btn-sm" type="button" @click="resetFilter"><RefreshCw :size="15" />重置</button>
      </div>
    </section>

    <section class="panel">
      <div class="panel-head">
        <div>
          <div class="panel-title-row">
            <h3 class="panel-title">教学班列表</h3>
            <span class="filter-count">共 {{ offerings.length }} 条记录</span>
          </div>
          <p class="panel-sub">成绩提交后由管理员审核并发布至学生成绩单</p>
        </div>
        <button class="icon-button subtle" type="button" title="刷新列表" aria-label="刷新列表" @click="loadOfferings">
          <RefreshCw :size="17" />
        </button>
      </div>

      <div v-if="loading" class="loading-block"><span class="spinner dark"></span>正在加载教学班…</div>
      <EmptyState v-else-if="!offerings.length" title="没有符合条件的教学班" description="调整筛选条件，或新建一个教学班开始成绩管理。">
        <button class="btn btn-primary btn-sm" type="button" @click="openCreate"><Plus :size="15" />新增教学班</button>
      </EmptyState>
      <div v-else class="table-wrap table-scroll">
        <table class="data-table offering-table">
          <thead>
            <tr>
              <th>课程 / 班级</th>
              <th>授课教师</th>
              <th>学期与排课</th>
              <th class="numeric">已评 / 人数</th>
              <th class="numeric">平均分</th>
              <th>成绩状态</th>
              <th class="center">操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in offerings" :key="item.id">
              <td>
                <div class="course-cell">
                  <div class="course-emblem">{{ item.courseName.slice(0, 1) }}</div>
                  <div>
                    <div class="cell-main">{{ item.courseName }}</div>
                    <div class="cell-sub">
                      {{ item.courseCode }} · {{ item.className }}（{{ item.majorName }}）
                    </div>
                  </div>
                </div>
              </td>
              <td>
                <div class="cell-main small-name">{{ item.teacherName }}</div>
                <div class="cell-sub">{{ item.teacherNo }}</div>
              </td>
              <td>
                <div class="cell-main small-name">{{ semesterLabel(item.semester) }}</div>
                <div class="cell-sub">{{ item.schedule || '未排课' }} · {{ item.location || '未安排地点' }}</div>
              </td>
              <td class="numeric">
                <span class="strong">{{ item.gradedCount }}</span>
                <span class="slash">/</span>
                <span>{{ item.enrollmentCount }}</span>
                <div class="cell-sub">容量 {{ item.capacity }} 人</div>
              </td>
              <td class="numeric">
                <span class="strong">{{ formatScore(item.averageScore) }}</span>
                <div class="cell-sub" v-if="item.passRate !== null">及格率 {{ formatPercent(item.passRate) }}</div>
              </td>
              <td>
                <StatusBadge :status="item.gradeStatus" />
              </td>
              <td>
                <div class="table-actions offering-actions">
                  <button class="icon-button primary" type="button" title="查看成绩表" aria-label="查看成绩表" @click="openGrades(item)">
                    <ClipboardList :size="16" />
                  </button>
                  <button
                    class="icon-button"
                    type="button"
                    title="编辑教学班"
                    aria-label="编辑教学班"
                    :disabled="item.gradeStatus !== 'DRAFT'"
                    @click="openEdit(item)"
                  >
                    <Pencil :size="16" />
                  </button>
                  <button
                    class="icon-button"
                    type="button"
                    title="同步班级名单"
                    aria-label="同步班级名单"
                    :disabled="item.gradeStatus !== 'DRAFT'"
                    @click="askAction('sync', item)"
                  >
                    <RefreshCcw :size="16" />
                  </button>
                  <button
                    v-if="item.gradeStatus === 'SUBMITTED'"
                    class="icon-button publish"
                    type="button"
                    title="审核并发布成绩"
                    aria-label="审核并发布成绩"
                    @click="askAction('publish', item)"
                  >
                    <BadgeCheck :size="16" />
                  </button>
                  <button
                    v-if="item.gradeStatus !== 'DRAFT'"
                    class="icon-button"
                    type="button"
                    title="重新开放为草稿"
                    aria-label="重新开放为草稿"
                    @click="askAction('reopen', item)"
                  >
                    <Undo2 :size="16" />
                  </button>
                  <button
                    class="icon-button danger"
                    type="button"
                    title="删除教学班"
                    aria-label="删除教学班"
                    :disabled="item.gradeStatus !== 'DRAFT'"
                    @click="askAction('delete', item)"
                  >
                    <Trash2 :size="16" />
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <AppModal v-model="formOpen" :title="editing ? '编辑教学班' : '新增教学班'" subtitle="开课班级确定后会自动同步班级全部学生" :width="700">
      <div v-if="editing && editingOffering" class="edit-context">
        <div>
          <span>课程</span>
          <strong>{{ editingOffering.courseName }} · {{ editingOffering.courseCode }}</strong>
        </div>
        <div>
          <span>授课班级</span>
          <strong>{{ editingOffering.className }}</strong>
        </div>
        <div>
          <span>学期</span>
          <strong>{{ semesterLabel(editingOffering.semester) }}</strong>
        </div>
      </div>
      <form class="form-grid" @submit.prevent="saveOffering">
        <template v-if="!editing">
          <label class="field">
            <span>课程</span>
            <select v-model="form.courseId" class="input" required>
              <option value="" disabled>请选择课程</option>
              <option v-for="course in options.courses" :key="course.id" :value="course.id">
                {{ course.code }} · {{ course.name }}（{{ course.credits }} 学分）
              </option>
            </select>
          </label>
          <label class="field">
            <span>授课班级</span>
            <select v-model="form.classId" class="input" required>
              <option value="" disabled>请选择班级</option>
              <option v-for="item in options.classes" :key="item.id" :value="item.id">
                {{ item.name }} · {{ item.majorName }}
              </option>
            </select>
          </label>
          <label class="field">
            <span>学期</span>
            <select v-model="form.semester" class="input" required>
              <option value="" disabled>请选择学期</option>
              <option v-for="semester in options.semesters" :key="semester" :value="semester">{{ semesterLabel(semester) }}</option>
            </select>
          </label>
        </template>
        <label class="field">
          <span>授课教师</span>
          <select v-model="form.teacherId" class="input" required>
            <option value="" disabled>请选择教师</option>
            <option v-for="teacher in options.teachers" :key="teacher.id" :value="teacher.id">
              {{ teacher.name }} · {{ teacher.title }}
            </option>
          </select>
        </label>
        <label class="field">
          <span>课程容量</span>
          <input v-model.number="form.capacity" class="input" type="number" min="1" max="500" required />
        </label>
        <label class="field">
          <span>平时成绩占比（%）</span>
          <input v-model.number="form.regularWeightPercent" class="input" type="number" min="0" max="100" step="1" required />
        </label>
        <label class="field">
          <span>上课时间</span>
          <input v-model.trim="form.schedule" class="input" placeholder="如 周一 3-4 节" maxlength="80" />
        </label>
        <label class="field">
          <span>上课地点</span>
          <input v-model.trim="form.location" class="input" placeholder="如 综合楼 A301" maxlength="80" />
        </label>
        <p class="inline-note span-2">
          <Info :size="15" />
          <span>
            总评成绩 = 平时成绩 × {{ form.regularWeightPercent }}% + 期末成绩 × {{ 100 - Number(form.regularWeightPercent) }}%；
            修改占比会重新计算已录成绩。
          </span>
        </p>
        <p v-if="formError" class="form-error span-2">{{ formError }}</p>
      </form>
      <template #footer>
        <button class="btn btn-ghost" type="button" @click="formOpen = false">取消</button>
        <button class="btn btn-primary" type="button" :disabled="saving" @click="saveOffering">
          <span v-if="saving" class="spinner small"></span>{{ editing ? '保存修改' : '创建并同步名单' }}
        </button>
      </template>
    </AppModal>

    <AppModal
      v-model="gradeModal.open"
      :title="gradeModal.title"
      :subtitle="gradeModal.subtitle"
      :width="1000"
      body-class="grade-modal-body"
    >
      <div v-if="gradeModal.loading" class="loading-block"><span class="spinner dark"></span>正在加载成绩表…</div>
      <div v-else-if="gradeModal.error" class="modal-error">
        <TriangleAlert :size="22" />
        <p>{{ gradeModal.error }}</p>
      </div>
      <template v-else-if="gradeSheet">
        <div class="grade-stat-row">
          <div><span>学生总数</span><strong>{{ gradeSheet.summary.total }}</strong></div>
          <div><span>已录入</span><strong>{{ gradeSheet.summary.complete }}</strong></div>
          <div><span>平均分</span><strong>{{ formatScore(gradeSheet.summary.averageScore) }}</strong></div>
          <div><span>最高 / 最低</span><strong>{{ formatScore(gradeSheet.summary.highestScore) }} / {{ formatScore(gradeSheet.summary.lowestScore) }}</strong></div>
          <div><span>及格率</span><strong>{{ formatPercent(gradeSheet.summary.passRate) }}</strong></div>
          <div><span>不及格</span><strong class="danger-text">{{ gradeSheet.summary.failCount }}</strong></div>
        </div>
        <div class="grade-meta-line">
          <span><CalendarDays :size="14" />{{ formatDate(gradeSheet.offering.createdAt) }} 创建</span>
          <span><Clock3 :size="14" />{{ gradeSheet.offering.schedule || '未排课' }}</span>
          <span><MapPin :size="14" />{{ gradeSheet.offering.location || '未安排地点' }}</span>
          <span><Percent :size="14" />平时 {{ Math.round(Number(gradeSheet.offering.regularWeight) * 100) }}%</span>
        </div>
        <div class="table-wrap grade-table-wrap">
          <table class="data-table grade-table">
            <thead>
              <tr>
                <th>学生</th>
                <th class="numeric">平时</th>
                <th class="numeric">期末</th>
                <th class="numeric">总评</th>
                <th class="numeric">绩点</th>
                <th>等级</th>
                <th>备注</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="row in gradeSheet.rows" :key="row.enrollmentId">
                <td>
                  <div class="cell-main">{{ row.studentName }}</div>
                  <div class="cell-sub">{{ row.studentNo }} · {{ row.className }}</div>
                </td>
                <td class="numeric">{{ formatScore(row.regularScore) }}</td>
                <td class="numeric">{{ formatScore(row.examScore) }}</td>
                <td class="numeric"><span class="strong">{{ formatScore(row.finalScore) }}</span></td>
                <td class="numeric">{{ formatGpa(row.gradePoint) }}</td>
                <td>
                  <span v-if="row.letterGrade" class="letter-grade" :class="gradeTone(row.finalScore)">
                    {{ row.letterGrade }}
                  </span>
                  <span v-else class="text-muted">—</span>
                </td>
                <td class="remark-cell">{{ row.remark || '—' }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </template>
      <template #footer>
        <button class="btn btn-ghost" type="button" @click="gradeModal.open = false">关闭</button>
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
import {
  BadgeCheck,
  CalendarDays,
  Clock3,
  ClipboardList,
  Info,
  Layers,
  MapPin,
  Pencil,
  Percent,
  Plus,
  RefreshCcw,
  RefreshCw,
  Search,
  Trash2,
  TriangleAlert,
  Undo2,
} from 'lucide-vue-next'
import { adminApi } from '../../api'
import { useMeta } from '../../composables/useMeta'
import { useToast } from '../../composables/useToast'
import { formatDate, formatGpa, formatPercent, formatScore, semesterLabel } from '../../utils/format'
import AppModal from '../../components/AppModal.vue'
import ConfirmDialog from '../../components/ConfirmDialog.vue'
import EmptyState from '../../components/EmptyState.vue'
import StatusBadge from '../../components/StatusBadge.vue'

const toast = useToast()
const { options, loadMeta } = useMeta()

const loading = ref(true)
const offerings = ref([])
const filter = reactive({
  keyword: '',
  semester: '',
  teacherId: '',
  majorId: '',
  gradeStatus: '',
})

const statusCounts = computed(() => {
  const counts = { DRAFT: 0, SUBMITTED: 0, PUBLISHED: 0 }
  offerings.value.forEach((item) => {
    if (counts[item.gradeStatus] !== undefined) counts[item.gradeStatus] += 1
  })
  return counts
})

const formOpen = ref(false)
const editing = ref(false)
const editingOffering = ref(null)
const saving = ref(false)
const formError = ref('')
const editingId = ref(null)
const form = reactive({
  courseId: '',
  teacherId: '',
  classId: '',
  semester: '',
  capacity: 50,
  regularWeightPercent: 40,
  schedule: '',
  location: '',
})

const gradeModal = reactive({ open: false, loading: false, error: '', title: '成绩表', subtitle: '' })
const gradeSheet = ref(null)

const dialog = reactive({
  open: false,
  action: '',
  row: null,
  title: '',
  message: '',
  confirmText: '确定',
  danger: true,
})
const dialogLoading = ref(false)

async function loadOfferings() {
  loading.value = true
  try {
    offerings.value =
      (await adminApi.offerings({
        keyword: filter.keyword.trim() || undefined,
        semester: filter.semester || undefined,
        teacherId: filter.teacherId || undefined,
        majorId: filter.majorId || undefined,
        gradeStatus: filter.gradeStatus || undefined,
      })) || []
  } catch (error) {
    toast.error(error.message || '教学班加载失败')
  } finally {
    loading.value = false
  }
}

function resetFilter() {
  Object.assign(filter, { keyword: '', semester: '', teacherId: '', majorId: '', gradeStatus: '' })
  loadOfferings()
}

function resetForm() {
  formError.value = ''
  editingId.value = null
  editingOffering.value = null
  Object.assign(form, {
    courseId: '',
    teacherId: '',
    classId: '',
    semester: options.value?.semesters?.[0] || '',
    capacity: 50,
    regularWeightPercent: 40,
    schedule: '',
    location: '',
  })
}

function openCreate() {
  editing.value = false
  resetForm()
  formOpen.value = true
}

function openEdit(item) {
  if (item.gradeStatus !== 'DRAFT') return
  editing.value = true
  resetForm()
  editingId.value = item.id
  editingOffering.value = item
  Object.assign(form, {
    courseId: item.courseId,
    teacherId: item.teacherId,
    classId: item.classId,
    semester: item.semester,
    capacity: item.capacity,
    regularWeightPercent: Math.round(Number(item.regularWeight) * 100),
    schedule: item.schedule || '',
    location: item.location || '',
  })
  formOpen.value = true
}

async function saveOffering() {
  formError.value = ''
  if (!editing.value && (!form.courseId || !form.classId || !form.semester)) {
    return (formError.value = '请选择课程、授课班级与学期')
  }
  if (!form.teacherId) return (formError.value = '请选择授课教师')
  if (!form.capacity || form.capacity < 1) return (formError.value = '课程容量至少为 1')
  if (form.regularWeightPercent === '' || Number(form.regularWeightPercent) < 0 || Number(form.regularWeightPercent) > 100) {
    return (formError.value = '平时成绩占比需在 0% 到 100% 之间')
  }
  saving.value = true
  try {
    const common = {
      teacherId: Number(form.teacherId),
      schedule: form.schedule || null,
      location: form.location || null,
      capacity: Number(form.capacity),
      regularWeight: Number(form.regularWeightPercent) / 100,
    }
    if (editing.value) {
      await adminApi.updateOffering(editingId.value, common)
      toast.success('教学班信息已更新')
    } else {
      const result = await adminApi.createOffering({
        ...common,
        courseId: Number(form.courseId),
        classId: Number(form.classId),
        semester: form.semester,
      })
      toast.success(`教学班创建成功，已自动同步 ${result.enrollmentCount} 名学生`)
    }
    formOpen.value = false
    await loadOfferings()
  } catch (error) {
    formError.value = error.message || '保存失败'
  } finally {
    saving.value = false
  }
}

async function openGrades(item) {
  Object.assign(gradeModal, {
    open: true,
    loading: true,
    error: '',
    title: `成绩表 · ${item.courseName}`,
    subtitle: `${item.className} · ${item.teacherName} · ${semesterLabel(item.semester)}`,
  })
  gradeSheet.value = null
  try {
    gradeSheet.value = await adminApi.offeringGrades(item.id)
  } catch (error) {
    gradeModal.error = error.message || '成绩表加载失败'
  } finally {
    gradeModal.loading = false
  }
}

function askAction(action, item) {
  const configs = {
    sync: {
      title: '同步班级学生名单',
      message: `将班级“${item.className}”的最新学生名单同步到《${item.courseName}》教学班。已存在学生不会重复添加；若班级人数超过容量，同步会失败。`,
      confirmText: '同步名单',
      danger: false,
    },
    publish: {
      title: '审核并发布成绩',
      message: `确定发布《${item.courseName}》教学班的成绩吗？发布后学生可在成绩单中查询，成绩将无法由教师修改。`,
      confirmText: '发布成绩',
      danger: false,
    },
    reopen: {
      title: '重新开放成绩',
      message: `确定将《${item.courseName}》重新开放为草稿吗？已发布成绩会从学生成绩单中撤回，教师需要重新提交成绩。`,
      confirmText: '重新开放',
      danger: true,
    },
    delete: {
      title: '删除教学班',
      message: `确定删除《${item.courseName}》教学班吗？该教学班当前有 ${item.enrollmentCount} 名学生，操作会同时删除选课与成绩记录。`,
      confirmText: '删除教学班',
      danger: true,
    },
  }
  const config = configs[action]
  Object.assign(dialog, { open: true, action, row: item, ...config })
}

async function confirmAction() {
  if (!dialog.row) return
  dialogLoading.value = true
  try {
    const id = dialog.row.id
    if (dialog.action === 'sync') {
      const result = await adminApi.syncOfferingStudents(id)
      toast.success(`名单已同步，新增 ${result.added} 名学生，当前共 ${result.total} 人`)
    } else if (dialog.action === 'publish') {
      await adminApi.publishOffering(id)
      toast.success('成绩已发布，学生现在可以查询')
    } else if (dialog.action === 'reopen') {
      await adminApi.reopenOffering(id)
      toast.success('教学班已重新开放为草稿')
    } else if (dialog.action === 'delete') {
      await adminApi.deleteOffering(id)
      toast.success('教学班已删除')
    }
    dialog.open = false
    if (gradeModal.open) gradeModal.open = false
    await loadOfferings()
  } catch (error) {
    toast.error(error.message || '操作失败')
  } finally {
    dialogLoading.value = false
  }
}

function gradeTone(score) {
  if (score === null || score === undefined) return 'none'
  const value = Number(score)
  if (value >= 85) return 'good'
  if (value >= 60) return 'warn'
  return 'fail'
}

onMounted(async () => {
  try {
    await loadMeta()
  } catch (error) {
    toast.error(error.message || '基础选项加载失败')
  }
  await loadOfferings()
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

.workflow-overview {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 16px;
}

.flow-cell {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 18px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: #fff;
  box-shadow: var(--shadow-sm);
}

.flow-dot {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  background: var(--primary);
  box-shadow: 0 0 0 5px rgba(47, 92, 246, 0.1);
  flex: 0 0 auto;
}

.flow-dot.draft {
  background: #f0a020;
  box-shadow: 0 0 0 5px rgba(240, 160, 32, 0.12);
}

.flow-dot.submitted {
  background: #3d6cf6;
}

.flow-dot.published {
  background: #10a794;
  box-shadow: 0 0 0 5px rgba(16, 167, 148, 0.12);
}

.flow-cell small {
  display: block;
  color: var(--muted);
  font-size: 10.5px;
}

.flow-cell strong {
  color: var(--ink);
  font-size: 22px;
  font-weight: 720;
  line-height: 1.2;
}

.flow-cell em {
  margin-left: 4px;
  color: var(--muted);
  font-size: 10.5px;
  font-style: normal;
}

.course-cell {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 220px;
}

.course-emblem {
  display: grid;
  place-items: center;
  flex: 0 0 34px;
  width: 34px;
  height: 34px;
  border-radius: 11px;
  color: #3152d8;
  background: #e4ebff;
  font-size: 13px;
  font-weight: 700;
}

.small-name {
  font-size: 12px;
}

.slash {
  margin: 0 2px;
  color: #b7c1d3;
}

.offering-actions {
  justify-content: flex-end;
  min-width: 168px;
  max-width: 200px;
}

.offering-actions .icon-button:disabled {
  cursor: not-allowed;
  opacity: 0.35;
}

.icon-button.publish {
  color: #0a8877;
  background: #e9faf6;
}

.id-context,
.edit-context {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 1px;
  margin-bottom: 18px;
  border: 1px solid #e9edf5;
  border-radius: 12px;
  overflow: hidden;
  background: #e9edf5;
}

.edit-context > div {
  padding: 11px 14px;
  background: #f9fbff;
}

.edit-context span {
  display: block;
  margin-bottom: 3px;
  color: var(--muted);
  font-size: 10.5px;
}

.edit-context strong {
  font-size: 12px;
  font-weight: 650;
}

.grade-stat-row {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 10px;
  margin-bottom: 14px;
}

.grade-stat-row > div {
  padding: 11px 12px;
  border-radius: 11px;
  background: #f7f9fd;
  border: 1px solid #eef2f8;
}

.grade-stat-row span {
  display: block;
  margin-bottom: 4px;
  color: var(--muted);
  font-size: 10px;
}

.grade-stat-row strong {
  font-size: 16px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}

.danger-text {
  color: #c62944;
}

.grade-meta-line {
  display: flex;
  flex-wrap: wrap;
  gap: 14px;
  margin-bottom: 12px;
  color: var(--muted);
  font-size: 11px;
}

.grade-meta-line span {
  display: inline-flex;
  align-items: center;
  gap: 5px;
}

.grade-table-wrap {
  max-height: 420px;
  overflow: auto;
  border: 1px solid #edf1f7;
  border-radius: 12px;
}

.grade-table th {
  position: sticky;
  top: 0;
  z-index: 1;
}

.grade-table .letter-grade {
  height: 26px;
  min-width: 30px;
  font-size: 11px;
}

.remark-cell {
  max-width: 190px;
  color: var(--muted);
  font-size: 11px;
  white-space: normal;
}

.modal-error {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 28px 16px;
  color: #c62944;
  font-size: 12.5px;
}

@media (max-width: 1050px) {
  .workflow-overview {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .grade-stat-row {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

@media (max-width: 640px) {
  .workflow-overview {
    grid-template-columns: 1fr;
  }

  .grade-stat-row {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .edit-context {
    grid-template-columns: 1fr;
  }
}
</style>
