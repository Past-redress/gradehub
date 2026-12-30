<template>
  <div class="grade-entry-page">
    <div class="grade-nav">
      <button class="back-link" type="button" @click="goBack"><ArrowLeft :size="16" />返回我的教学班</button>
      <button class="btn btn-ghost btn-sm" type="button" :disabled="loading || refreshing" @click="fetchSheet()">
        <RefreshCw :size="15" :class="{ spinning: loading || refreshing }" />刷新
      </button>
    </div>

    <div v-if="loading" class="loading-block panel"><span class="spinner dark"></span>正在加载成绩录入表…</div>
    <EmptyState v-else-if="error" title="成绩单加载失败" :description="error">
      <button class="btn btn-primary btn-sm" type="button" @click="fetchSheet()">重新加载</button>
    </EmptyState>

    <template v-else-if="sheet">
      <section class="grade-hero panel">
        <div class="hero-main">
          <div class="hero-tags">
            <span class="soft-chip" :class="CATEGORY_TONES[sheet.offering.category] || ''">{{ sheet.offering.category }}</span>
            <StatusBadge :status="sheet.offering.gradeStatus" />
          </div>
          <h1>{{ sheet.offering.courseName }}</h1>
          <p class="hero-class">
            <GraduationCap :size="15" />
            {{ sheet.offering.className }} · {{ sheet.offering.majorName }}
            <span class="dot">·</span>
            {{ sheet.offering.courseCode }} · {{ formatNumber(sheet.offering.credits, 1) }} 学分
          </p>
          <div class="hero-meta">
            <span><CalendarDays :size="14" />{{ semesterLabel(sheet.offering.semester) }}</span>
            <span><Clock3 :size="14" />{{ sheet.offering.schedule || '未排课' }}</span>
            <span><MapPin :size="14" />{{ sheet.offering.location || '未安排地点' }}</span>
            <span><Percent :size="14" />平时 {{ weightPercent }}% / 期末 {{ 100 - weightPercent }}%</span>
          </div>
        </div>
        <div class="hero-stamp">
          <div class="stamp-ring" :style="{ '--progress': completionRate }">
            <div class="stamp-inner">
              <strong>{{ completionRate }}<small>%</small></strong>
              <span>录入完成度</span>
            </div>
          </div>
        </div>
      </section>

      <section class="grade-summary panel">
        <div class="summary-intro">
          <div class="summary-icon"><ClipboardPenLine :size="20" /></div>
          <div>
            <h3>成绩录入概览</h3>
            <p>{{ sheet.offering.enrollmentCount }} 名学生 · 已录入 {{ localStats.complete }} 人</p>
          </div>
        </div>
        <div class="summary-grid">
          <div>
            <span>学生总数</span>
            <strong>{{ localStats.total }}</strong>
          </div>
          <div>
            <span>完整成绩</span>
            <strong>{{ localStats.complete }}</strong>
          </div>
          <div>
            <span>待补录</span>
            <strong :class="{ warning: localStats.missing > 0 }">{{ localStats.missing }}</strong>
          </div>
          <div>
            <span>当前平均分</span>
            <strong>{{ formatScore(localStats.average) }}</strong>
          </div>
          <div>
            <span>当前及格率</span>
            <strong>{{ formatPercent(localStats.passRate) }}</strong>
          </div>
        </div>
      </section>

      <section class="panel grade-panel">
        <div class="panel-head grade-panel-head">
          <div>
            <div class="panel-title-row">
              <h3 class="panel-title">成绩明细</h3>
              <span v-if="dirty && canEdit" class="dirty-badge">有未保存修改</span>
              <span v-else-if="canEdit" class="saved-badge">当前已保存</span>
            </div>
            <p class="panel-sub">
              {{ canEdit ? '总评与等级按平时 / 期末占比自动计算并实时预览' : statusNote }}
            </p>
          </div>
          <div v-if="canEdit" class="btn-row">
            <button
              class="btn btn-ghost btn-sm"
              type="button"
              :disabled="!dirty || saving || submitting"
              @click="saveDraft()"
            >
              <span v-if="saving" class="spinner small dark"></span><Save v-else :size="15" />保存草稿
            </button>
            <button
              class="btn btn-primary btn-sm"
              type="button"
              :disabled="saving || submitting || !rows.length"
              @click="openSubmit"
            >
              <span v-if="submitting" class="spinner small"></span><Send v-else :size="15" />提交成绩
            </button>
          </div>
        </div>

        <div v-if="!canEdit" class="status-banner" :class="sheet.offering.gradeStatus.toLowerCase()">
          <CircleCheck v-if="sheet.offering.gradeStatus === 'PUBLISHED'" :size="17" />
          <Clock3 v-else :size="17" />
          <span>{{ statusNote }}</span>
        </div>

        <EmptyState
          v-if="!rows.length"
          title="教学班暂无学生"
          description="请联系教务管理员同步授课班级名单，或检查教学班容量与班级归属。"
        >
          <button class="btn btn-ghost btn-sm" type="button" @click="goBack"><ArrowLeft :size="15" />返回教学班</button>
        </EmptyState>
        <div v-else class="table-wrap grade-table-wrap">
          <table class="data-table grade-table">
            <thead>
              <tr>
                <th class="seq-col">序号</th>
                <th>学生</th>
                <th class="score-col">平时成绩</th>
                <th class="score-col">期末成绩</th>
                <th class="numeric">总评</th>
                <th class="numeric">绩点</th>
                <th>等级</th>
                <th class="remark-col">备注</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(row, index) in rows" :key="row.enrollmentId">
                <td class="seq-col">{{ index + 1 }}</td>
                <td>
                  <div class="cell-main">{{ row.studentName }}</div>
                  <div class="cell-sub">{{ row.studentNo }} · {{ row.className }}</div>
                </td>
                <td class="score-col">
                  <template v-if="canEdit">
                    <input
                      v-model.number="row.regularScore"
                      class="score-input"
                      :class="{ invalid: isInvalidScore(row.regularScore) }"
                      type="number"
                      min="0"
                      max="100"
                      step="0.5"
                      placeholder="—"
                      :disabled="saving || submitting"
                      @input="markDirty"
                    />
                  </template>
                  <span v-else>{{ formatScore(row.regularScore) }}</span>
                </td>
                <td class="score-col">
                  <template v-if="canEdit">
                    <input
                      v-model.number="row.examScore"
                      class="score-input"
                      :class="{ invalid: isInvalidScore(row.examScore) }"
                      type="number"
                      min="0"
                      max="100"
                      step="0.5"
                      placeholder="—"
                      :disabled="saving || submitting"
                      @input="markDirty"
                    />
                  </template>
                  <span v-else>{{ formatScore(row.examScore) }}</span>
                </td>
                <td class="numeric">
                  <span class="final-preview" :class="{ empty: previewFinal(row) === null }">{{ formatScore(previewFinal(row)) }}</span>
                </td>
                <td class="numeric">{{ formatGpa(previewPoint(row)) }}</td>
                <td>
                  <span v-if="previewLetter(row)" class="letter-grade" :class="letterTone(previewFinal(row))">
                    {{ previewLetter(row) }}
                  </span>
                  <span v-else class="text-muted">—</span>
                </td>
                <td class="remark-col">
                  <input
                    v-if="canEdit"
                    v-model.trim="row.remark"
                    class="remark-input"
                    maxlength="255"
                    placeholder="选填"
                    :disabled="saving || submitting"
                    @input="markDirty"
                  />
                  <span v-else class="remark-text">{{ row.remark || '—' }}</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <div v-if="canEdit && rows.length" class="inline-note grade-note">
          <Info :size="15" />
          <span>
            平时成绩与期末成绩均在 0–100 分之间。全部学生录完后可提交成绩；提交后教师端锁定，由教务管理员审核发布。
          </span>
        </div>
      </section>
    </template>

    <ConfirmDialog
      v-model="dialog.open"
      :title="dialog.title"
      :message="dialog.message"
      :confirm-text="dialog.confirmText"
      :danger="false"
      :loading="dialogLoading"
      @confirm="confirmSubmit"
    />
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { onBeforeRouteLeave, useRoute, useRouter } from 'vue-router'
import {
  ArrowLeft,
  CalendarDays,
  CircleCheck,
  ClipboardPenLine,
  Clock3,
  GraduationCap,
  Info,
  MapPin,
  Percent,
  RefreshCw,
  Save,
  Send,
} from 'lucide-vue-next'
import { teacherApi } from '../../api'
import { useToast } from '../../composables/useToast'
import { CATEGORY_TONES, GRADE_STATUS } from '../../utils/constants'
import { formatGpa, formatNumber, formatPercent, formatScore, semesterLabel } from '../../utils/format'
import ConfirmDialog from '../../components/ConfirmDialog.vue'
import EmptyState from '../../components/EmptyState.vue'
import StatusBadge from '../../components/StatusBadge.vue'

const route = useRoute()
const router = useRouter()
const toast = useToast()

const loading = ref(true)
const refreshing = ref(false)
const saving = ref(false)
const submitting = ref(false)
const error = ref('')
const sheet = ref(null)
const rows = ref([])
const dirty = ref(false)

const dialog = reactive({ open: false, title: '提交成绩', message: '', confirmText: '提交成绩' })
const dialogLoading = ref(false)

const canEdit = computed(() => sheet.value?.offering?.gradeStatus === 'DRAFT')
const weightPercent = computed(() => Math.round(Number(sheet.value?.offering?.regularWeight || 0.4) * 100))

const statusNote = computed(() => {
  const status = sheet.value?.offering?.gradeStatus
  if (status === 'SUBMITTED') {
    return '成绩已提交，等待教务管理员审核发布。提交后教师端已锁定，如需调整请联系管理员重新开放。'
  }
  if (status === 'PUBLISHED') {
    return '成绩已发布，学生可在成绩单中查询。如需修改，请联系教务管理员重新开放教学班。'
  }
  return '当前为草稿状态，可录入、修改并保存成绩，确认无误后提交。'
})

const localStats = computed(() => {
  const finals = rows.value.map((row) => previewFinal(row)).filter((value) => value !== null)
  const complete = finals.length
  const total = rows.value.length
  const missing = total - complete
  const average = complete ? Math.round((finals.reduce((sum, value) => sum + value, 0) / complete) * 10) / 10 : null
  const passCount = finals.filter((value) => value >= 60).length
  const passRate = complete ? Math.round((passCount / complete) * 1000) / 10 : null
  return { total, complete, missing, average, passRate }
})

const completionRate = computed(() => {
  if (!localStats.value.total) return 0
  return Math.round((localStats.value.complete / localStats.value.total) * 100)
})

function parseScore(value) {
  if (value === '' || value === null || value === undefined) return null
  const number = Number(value)
  return Number.isFinite(number) ? number : NaN
}

function isInvalidScore(value) {
  const number = parseScore(value)
  return number !== null && (Number.isNaN(number) || number < 0 || number > 100)
}

function previewFinal(row) {
  const regular = parseScore(row.regularScore)
  const exam = parseScore(row.examScore)
  if (regular === null || exam === null || Number.isNaN(regular) || Number.isNaN(exam)) return null
  const weight = Number(sheet.value?.offering?.regularWeight || 0.4)
  const value = regular * weight + exam * (1 - weight)
  return Math.round((value + Number.EPSILON) * 10) / 10
}

function previewPoint(row) {
  const score = previewFinal(row)
  if (score === null) return null
  let point = 0
  if (score >= 90) point = 4
  else if (score >= 85) point = 3.7
  else if (score >= 82) point = 3.3
  else if (score >= 78) point = 3
  else if (score >= 75) point = 2.7
  else if (score >= 72) point = 2.3
  else if (score >= 68) point = 2
  else if (score >= 64) point = 1.5
  else if (score >= 60) point = 1
  return point
}

function previewLetter(row) {
  const score = previewFinal(row)
  if (score === null) return ''
  if (score >= 90) return 'A'
  if (score >= 85) return 'A-'
  if (score >= 82) return 'B+'
  if (score >= 78) return 'B'
  if (score >= 75) return 'B-'
  if (score >= 72) return 'C+'
  if (score >= 68) return 'C'
  if (score >= 64) return 'C-'
  if (score >= 60) return 'D'
  return 'F'
}

function letterTone(score) {
  if (score === null) return 'none'
  if (score >= 85) return 'good'
  if (score >= 60) return 'warn'
  return 'fail'
}

function markDirty() {
  if (canEdit.value) dirty.value = true
}

async function fetchSheet({ silent = false } = {}) {
  if (!silent) {
    loading.value = true
    error.value = ''
  } else {
    refreshing.value = true
  }
  try {
    const data = await teacherApi.grades(route.params.id)
    sheet.value = data
    rows.value = (data.rows || []).map((row) => ({ ...row }))
    dirty.value = false
  } catch (err) {
    if (silent) {
      toast.error(err.message || '刷新成绩单失败')
    } else {
      error.value = err.message || '请稍后重试'
      sheet.value = null
      toast.error(error.value)
    }
  } finally {
    loading.value = false
    refreshing.value = false
  }
}

function buildRecords() {
  return rows.value.map((row) => ({
    enrollmentId: row.enrollmentId,
    regularScore: parseScore(row.regularScore),
    examScore: parseScore(row.examScore),
    remark: (row.remark || '').trim() || null,
  }))
}

function validateScores() {
  const invalid = rows.value.some((row) => isInvalidScore(row.regularScore) || isInvalidScore(row.examScore))
  if (invalid) {
    toast.error('成绩必须为 0–100 之间的数字，请检查标红的输入框')
    return false
  }
  return true
}

async function saveDraft({ notify = true, reload = true } = {}) {
  if (!canEdit.value) return false
  if (!validateScores()) return false
  saving.value = true
  try {
    await teacherApi.saveGrades(route.params.id, { records: buildRecords() })
    dirty.value = false
    if (reload) await fetchSheet({ silent: true })
    else {
      rows.value = rows.value.map((row) => ({
        ...row,
        finalScore: previewFinal(row),
        gradePoint: previewPoint(row),
        letterGrade: previewLetter(row),
      }))
    }
    if (notify) toast.success('成绩草稿已保存')
    return true
  } catch (err) {
    toast.error(err.message || '成绩保存失败')
    return false
  } finally {
    saving.value = false
  }
}

function openSubmit() {
  if (!rows.value.length) return
  if (localStats.value.missing > 0) {
    toast.info(`还有 ${localStats.value.missing} 名学生的成绩未完整录入，请补全后再提交`)
    return
  }
  Object.assign(dialog, {
    open: true,
    title: '提交成绩',
    message: `${localStats.value.total} 名学生的成绩已完整录入。${dirty.value ? '当前修改会先自动保存，然后' : ''}提交后教师端将锁定，需教务管理员审核发布。确认提交吗？`,
    confirmText: dirty.value ? '保存并提交' : '提交成绩',
  })
}

async function confirmSubmit() {
  dialogLoading.value = true
  try {
    if (dirty.value) {
      const saved = await saveDraft({ notify: false, reload: false })
      if (!saved) return
    }
    submitting.value = true
    await teacherApi.submitGrades(route.params.id)
    dialog.open = false
    toast.success('成绩已提交，等待教务管理员审核')
    await fetchSheet({ silent: true })
  } catch (err) {
    toast.error(err.message || '提交失败，请稍后重试')
    await fetchSheet({ silent: true })
  } finally {
    submitting.value = false
    dialogLoading.value = false
  }
}

function goBack() {
  router.push({ name: 'teacher-offerings' })
}

function handleBeforeUnload(event) {
  if (!dirty.value) return
  event.preventDefault()
  event.returnValue = ''
}

onBeforeRouteLeave(() => {
  if (dirty.value) {
    return window.confirm('有未保存的成绩修改，确定离开当前页面吗？')
  }
  return true
})

watch(
  () => route.params.id,
  () => {
    if (route.name === 'teacher-grades') fetchSheet()
  },
)

onMounted(() => {
  window.addEventListener('beforeunload', handleBeforeUnload)
  fetchSheet()
})

onBeforeUnmount(() => {
  window.removeEventListener('beforeunload', handleBeforeUnload)
})
</script>

<style scoped>
.grade-entry-page {
  display: flex;
  flex-direction: column;
}

.grade-nav {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
}

.back-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: #5b6a82;
  font-size: 12px;
  font-weight: 600;
}

.back-link:hover {
  color: var(--primary);
}

.grade-hero {
  display: flex;
  justify-content: space-between;
  gap: 24px;
  margin-bottom: 16px;
  padding: 24px;
  background:
    radial-gradient(circle at 87% 20%, rgba(47, 92, 246, 0.09), transparent 30%),
    linear-gradient(135deg, #ffffff 0%, #f7faff 100%);
}

.hero-tags {
  display: flex;
  align-items: center;
  gap: 9px;
}

.hero-main h1 {
  margin: 12px 0 8px;
  color: var(--ink);
  font-size: 24px;
  font-weight: 740;
  letter-spacing: -0.025em;
}

.hero-class {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  margin: 0;
  color: #63718a;
  font-size: 12px;
}

.hero-class svg {
  color: #7d8ba1;
}

.dot {
  color: #c0c9d8;
}

.hero-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 10px 18px;
  margin-top: 16px;
  color: var(--muted);
  font-size: 11px;
}

.hero-meta span {
  display: inline-flex;
  align-items: center;
  gap: 5px;
}

.hero-meta svg {
  color: #8e9bb0;
}

.hero-stamp {
  display: grid;
  place-items: center;
  flex: 0 0 auto;
}

.stamp-ring {
  display: grid;
  place-items: center;
  width: 122px;
  height: 122px;
  border-radius: 50%;
  background: conic-gradient(var(--primary) calc(var(--progress) * 1%), #e7edf9 0);
  box-shadow: 0 12px 28px rgba(47, 92, 246, 0.12);
}

.stamp-inner {
  display: grid;
  place-items: center;
  width: 98px;
  height: 98px;
  border-radius: 50%;
  background: #fff;
}

.stamp-inner strong {
  color: var(--ink);
  font-size: 27px;
  font-weight: 760;
  line-height: 1;
}

.stamp-inner strong small {
  font-size: 13px;
  font-weight: 550;
}

.stamp-inner span {
  margin-top: 4px;
  color: var(--muted);
  font-size: 9.5px;
}

.grade-summary {
  display: flex;
  align-items: center;
  gap: 26px;
  margin-bottom: 16px;
  padding: 18px 22px;
}

.summary-intro {
  display: flex;
  align-items: center;
  gap: 11px;
  min-width: 190px;
}

.summary-icon {
  display: grid;
  place-items: center;
  width: 40px;
  height: 40px;
  border-radius: 12px;
  color: #3152d8;
  background: #e9efff;
}

.summary-intro h3 {
  margin: 0 0 4px;
  color: var(--ink);
  font-size: 13px;
  font-weight: 700;
}

.summary-intro p {
  margin: 0;
  color: var(--muted);
  font-size: 10.5px;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  flex: 1;
}

.summary-grid > div {
  padding: 2px 16px;
  border-left: 1px solid #edf0f6;
}

.summary-grid span {
  display: block;
  margin-bottom: 4px;
  color: var(--muted);
  font-size: 10px;
}

.summary-grid strong {
  color: var(--ink);
  font-size: 18px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}

.summary-grid strong.warning {
  color: #c62944;
}

.grade-panel {
  padding-bottom: 18px;
}

.grade-panel-head {
  flex-wrap: wrap;
  align-items: flex-start;
  gap: 14px;
}

.grade-panel .panel-head {
  margin-bottom: 12px;
}

.dirty-badge,
.saved-badge {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 3px 8px;
  border-radius: 6px;
  font-size: 10px;
  font-weight: 650;
}

.dirty-badge {
  color: #a96900;
  background: #fff6e3;
}

.saved-badge {
  color: #0b7d6e;
  background: #e9faf6;
}

.status-banner {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  margin-bottom: 14px;
  padding: 11px 13px;
  border-radius: 10px;
  color: #3152d8;
  background: #edf2ff;
  border: 1px solid #dbe5ff;
  font-size: 11.5px;
  line-height: 1.6;
}

.status-banner.published {
  color: #0b7d6e;
  background: #e9faf6;
  border-color: #c9f0e8;
}

.status-banner svg {
  flex: 0 0 auto;
  margin-top: 1px;
}

.grade-table-wrap {
  max-height: 560px;
  overflow: auto;
  border: 1px solid #edf1f7;
  border-radius: 12px;
}

.grade-table th {
  position: sticky;
  top: 0;
  z-index: 2;
}

.grade-table td {
  vertical-align: middle;
}

.seq-col {
  width: 44px;
  color: var(--muted);
  text-align: center;
  font-size: 10.5px;
}

.score-col {
  min-width: 104px;
}

.score-input {
  width: 92px;
  height: 34px;
  padding: 0 10px;
  border: 1px solid #dfe5ef;
  border-radius: 8px;
  color: var(--ink);
  background: #fff;
  font-size: 12.5px;
  font-weight: 620;
  font-variant-numeric: tabular-nums;
  transition: border-color 0.16s ease, box-shadow 0.16s ease;
}

.score-input:focus {
  outline: none;
  border-color: var(--primary);
  box-shadow: 0 0 0 3px rgba(47, 92, 246, 0.1);
}

.score-input.invalid {
  border-color: #e2526c;
  background: #fff7f8;
}

.score-input:disabled {
  color: #7d8ba0;
  background: #f7f9fc;
}

.final-preview {
  color: #2344c7;
  font-weight: 720;
  font-variant-numeric: tabular-nums;
}

.final-preview.empty {
  color: #b5bfce;
}

.remark-col {
  min-width: 160px;
}

.remark-input {
  width: 100%;
  height: 34px;
  padding: 0 9px;
  border: 1px solid #dfe5ef;
  border-radius: 8px;
  color: #52617b;
  background: #fff;
  font-size: 11.5px;
}

.remark-input:focus {
  outline: none;
  border-color: var(--primary);
  box-shadow: 0 0 0 3px rgba(47, 92, 246, 0.1);
}

.remark-text {
  display: block;
  max-width: 220px;
  color: var(--muted);
  font-size: 11px;
  line-height: 1.5;
  white-space: normal;
  overflow-wrap: anywhere;
}

.grade-note {
  margin-top: 14px;
}

.spinning {
  animation: spin 0.8s linear infinite;
}

@media (max-width: 1000px) {
  .grade-summary {
    flex-direction: column;
    align-items: stretch;
    gap: 16px;
  }

  .summary-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
    row-gap: 12px;
  }

  .summary-grid > div {
    padding-left: 0;
    border-left: 0;
  }
}

@media (max-width: 700px) {
  .grade-hero {
    flex-direction: column;
    padding: 20px;
  }

  .hero-stamp {
    justify-content: flex-start;
  }

  .summary-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .grade-panel-head {
    flex-direction: column;
    align-items: stretch;
  }
}
</style>
