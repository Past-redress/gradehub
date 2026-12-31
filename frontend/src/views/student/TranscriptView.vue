<template>
  <div class="transcript-page">
    <div v-if="loading" class="loading-block"><span class="spinner dark"></span>正在调取成绩单…</div>

    <EmptyState v-else-if="error" title="成绩单加载失败" :description="error">
      <button class="btn btn-primary btn-sm" type="button" @click="load()">重新加载</button>
    </EmptyState>

    <template v-else-if="transcript">
      <div class="print-letterhead">
        <div class="print-brand">
          <div class="print-mark">G</div>
          <div>
            <strong>GradeHub 大学成绩管理系统</strong>
            <span>STUDENT ACADEMIC TRANSCRIPT</span>
          </div>
        </div>
        <div class="print-date">
          <span>打印日期</span>
          <strong>{{ todayLabel }}</strong>
        </div>
      </div>

      <section class="transcript-banner panel">
        <div class="banner-main">
          <div class="banner-mark"><GraduationCap :size="26" /></div>
          <div class="banner-copy">
            <span class="banner-kicker">ACADEMIC RECORD · 已发布成绩</span>
            <h2>{{ student.name }}<small> 的成绩单</small></h2>
            <p>
              {{ student.studentNo }} · {{ student.majorName }} · {{ student.className }}
              <span class="dot">·</span>
              {{ student.gradeYear }} 级
              <template v-if="student.enrollmentYear"> · {{ student.enrollmentYear }} 年入学</template>
            </p>
          </div>
        </div>
        <div class="banner-actions no-print">
          <button class="btn btn-primary btn-sm" type="button" @click="printTranscript">
            <Printer :size="15" />打印成绩单
          </button>
          <RouterLink to="/student/analytics" class="btn btn-ghost btn-sm">
            <Activity :size="15" />学业分析
          </RouterLink>
        </div>
      </section>

      <section class="transcript-summary">
        <article class="summary-tile gpa-tile">
          <div class="tile-top">
            <span class="tile-icon"><Award :size="18" /></span>
            <span class="tile-label">累计绩点</span>
          </div>
          <strong class="tile-value">{{ formatGpa(summary.gpa) }}</strong>
          <p>按已修课程学分加权计算</p>
        </article>
        <article class="summary-tile">
          <div class="tile-top">
            <span class="tile-icon teal"><TrendingUp :size="18" /></span>
            <span class="tile-label">平均成绩</span>
          </div>
          <strong class="tile-value">{{ formatScore(summary.averageScore) }}</strong>
          <p>已发布课程总评平均分</p>
        </article>
        <article class="summary-tile">
          <div class="tile-top">
            <span class="tile-icon violet"><GraduationCap :size="18" /></span>
            <span class="tile-label">已获学分</span>
          </div>
          <strong class="tile-value">{{ formatNumber(summary.creditsEarned, 1) }}</strong>
          <p>共修读 {{ formatNumber(summary.totalCredits, 1) }} 学分</p>
        </article>
        <article class="summary-tile">
          <div class="tile-top">
            <span class="tile-icon blue"><BookOpen :size="18" /></span>
            <span class="tile-label">修读课程</span>
          </div>
          <strong class="tile-value">{{ formatNumber(summary.courseCount, 0) }}</strong>
          <p>及格率 {{ formatPercent(summary.passRate) }}</p>
        </article>
        <article class="summary-tile">
          <div class="tile-top">
            <span class="tile-icon rose"><TriangleAlert :size="18" /></span>
            <span class="tile-label">不及格课程</span>
          </div>
          <strong class="tile-value" :class="{ danger: summary.failedCount > 0 }">{{ formatNumber(summary.failedCount, 0) }}</strong>
          <p>{{ summary.failedCount > 0 ? '建议结合学业分析安排重修' : '所有已修课程均已通过' }}</p>
        </article>
      </section>

      <section class="transcript-panel panel">
        <div class="panel-head transcript-panel-head">
          <div>
            <h3 class="panel-title">课程成绩明细</h3>
            <p class="panel-sub">
              {{ semester ? semesterLabel(semester) : '全部学期' }} · 共 {{ records.length }} 门课程
            </p>
          </div>
          <div class="transcript-filter no-print">
            <select v-model="semester" class="input select" aria-label="选择学期" :disabled="refreshing" @change="load(true)">
              <option value="">全部学期</option>
              <option v-for="item in semesters" :key="item" :value="item">{{ semesterLabel(item) }}</option>
            </select>
            <button
              class="btn btn-ghost btn-sm"
              type="button"
              :disabled="refreshing"
              aria-label="刷新成绩单"
              title="刷新成绩单"
              @click="load(true)"
            >
              <RefreshCw :size="15" :class="{ spinning: refreshing }" />
            </button>
          </div>
        </div>

        <div v-if="!records.length" class="transcript-empty">
          <EmptyState
            :title="semester ? '该学期暂无已发布成绩' : '暂无已发布成绩'"
            :description="semester ? '可切换其他学期查看，成绩发布后会同步出现在这里。' : '课程成绩经教务管理员审核发布后，会显示在这份成绩单中。'"
          >
            <button v-if="semester" class="btn btn-ghost btn-sm no-print" type="button" @click="resetSemester">
              查看全部学期
            </button>
          </EmptyState>
        </div>

        <div v-else class="table-wrap transcript-table-wrap">
          <table class="data-table transcript-table">
            <thead>
              <tr>
                <th class="seq-col">#</th>
                <th>学期</th>
                <th>课程信息</th>
                <th>性质</th>
                <th class="numeric">学分</th>
                <th class="numeric">平时</th>
                <th class="numeric">期末</th>
                <th class="numeric">总评</th>
                <th class="numeric">绩点</th>
                <th>等级</th>
                <th>备注</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(record, index) in records" :key="record.id">
                <td class="seq-col">{{ index + 1 }}</td>
                <td class="semester-cell">{{ shortSemester(record.semester) }}</td>
                <td>
                  <div class="cell-main">{{ record.courseName }}</div>
                  <div class="cell-sub">{{ record.courseCode }} · {{ record.teacherName }}</div>
                </td>
                <td><span class="soft-chip" :class="CATEGORY_TONES[record.category] || ''">{{ record.category }}</span></td>
                <td class="numeric">{{ formatNumber(record.credits, 1) }}</td>
                <td class="numeric">{{ formatScore(record.regularScore) }}</td>
                <td class="numeric">{{ formatScore(record.examScore) }}</td>
                <td class="numeric"><strong class="final-score">{{ formatScore(record.finalScore) }}</strong></td>
                <td class="numeric">{{ formatGpa(record.gradePoint) }}</td>
                <td>
                  <span class="letter-grade" :class="`grade-${gradeTone(record.letterGrade)}`">{{ record.letterGrade || '—' }}</span>
                </td>
                <td class="remark-cell">{{ record.remark || '—' }}</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="transcript-footer">
          <span>注：本成绩单仅展示已由教务管理员审核发布的课程成绩。</span>
          <span>成绩单生成于 {{ todayLabel }}</span>
        </div>
      </section>
    </template>
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { Activity, Award, BookOpen, GraduationCap, Printer, RefreshCw, TrendingUp, TriangleAlert } from 'lucide-vue-next'
import { studentApi } from '../../api'
import { useToast } from '../../composables/useToast'
import { CATEGORY_TONES } from '../../utils/constants'
import { formatDate, formatGpa, formatNumber, formatPercent, formatScore, semesterLabel, shortSemester } from '../../utils/format'
import EmptyState from '../../components/EmptyState.vue'

const toast = useToast()
const loading = ref(true)
const refreshing = ref(false)
const error = ref('')
const semester = ref('')
const transcript = ref(null)

const student = computed(() => transcript.value?.student || {})
const summary = computed(() => transcript.value?.summary || {})
const semesters = computed(() => transcript.value?.semesters || [])
const records = computed(() => transcript.value?.records || [])
const todayLabel = formatDate(new Date())

function gradeTone(letter) {
  if (!letter) return 'none'
  if (letter.startsWith('A')) return 'excellent'
  if (letter.startsWith('B')) return 'good'
  if (letter.startsWith('C')) return 'medium'
  if (letter === 'D') return 'pass'
  return 'fail'
}

async function load(refresh = false) {
  const firstLoad = !transcript.value
  if (firstLoad) {
    loading.value = true
    error.value = ''
  } else {
    refreshing.value = true
  }
  try {
    const data = await studentApi.transcript(semester.value ? { semester: semester.value } : undefined)
    transcript.value = data
    if (refresh) toast.success('成绩单已刷新')
  } catch (err) {
    if (firstLoad) {
      error.value = err.message || '请稍后重试'
    } else {
      toast.error(err.message || '成绩单刷新失败')
    }
  } finally {
    loading.value = false
    refreshing.value = false
  }
}

function resetSemester() {
  semester.value = ''
  load()
}

function printTranscript() {
  document.body.classList.add('printing-transcript')
  window.print()
}

function clearPrintingState() {
  document.body.classList.remove('printing-transcript')
}

onMounted(() => {
  window.addEventListener('afterprint', clearPrintingState)
  load()
})

onBeforeUnmount(() => {
  window.removeEventListener('afterprint', clearPrintingState)
  clearPrintingState()
})
</script>

<style scoped>
.transcript-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.print-letterhead {
  display: none;
}

.transcript-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  padding: 22px 24px;
  background:
    radial-gradient(circle at 86% 20%, rgba(108, 108, 108, 0.08), transparent 32%),
    linear-gradient(135deg, #ffffff 0%, #f9f9f9 100%);
}

.banner-main {
  display: flex;
  align-items: center;
  gap: 15px;
  min-width: 0;
}

.banner-mark {
  display: grid;
  flex: 0 0 auto;
  place-items: center;
  width: 58px;
  height: 58px;
  border-radius: 17px;
  color: #ffffff;
  background: linear-gradient(145deg, #6c6c6c, #898989);
  box-shadow: 0 14px 26px rgba(108, 108, 108, 0.24);
}

.banner-copy {
  min-width: 0;
}

.banner-kicker {
  color: #8a8a8a;
  font-size: 9.5px;
  font-weight: 700;
  letter-spacing: 0.09em;
}

.banner-copy h2 {
  margin: 5px 0 6px;
  color: var(--ink);
  font-size: 23px;
  font-weight: 740;
  letter-spacing: -0.02em;
}

.banner-copy h2 small {
  color: #696969;
  font-size: 13px;
  font-weight: 550;
  letter-spacing: 0;
}

.banner-copy p {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 5px;
  margin: 0;
  color: var(--muted);
  font-size: 11.5px;
}

.dot {
  color: #c6c6c6;
}

.banner-actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 8px;
}

.transcript-summary {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 12px;
}

.summary-tile {
  padding: 16px 16px 15px;
  border: 1px solid rgba(233, 233, 233, 0.92);
  border-radius: 15px;
  background: #ffffff;
  box-shadow: var(--shadow-sm);
}

.tile-top {
  display: flex;
  align-items: center;
  gap: 7px;
}

.tile-icon {
  display: grid;
  place-items: center;
  width: 29px;
  height: 29px;
  border-radius: 9px;
  color: #8e8e8e;
  background: #f7f7f7;
}

.tile-icon.teal { color: #8d8d8d; background: #f6f6f6; }
.tile-icon.violet { color: #747474; background: #f1f1f1; }
.tile-icon.blue { color: #606060; background: #f2f2f2; }
.tile-icon.rose { color: #767676; background: #f4f4f4; }

.tile-label {
  color: var(--muted);
  font-size: 10.5px;
  font-weight: 600;
}

.tile-value {
  display: block;
  margin-top: 8px;
  color: var(--ink);
  font-size: 25px;
  font-weight: 760;
  line-height: 1.05;
  font-variant-numeric: tabular-nums;
}

.tile-value.danger {
  color: #767676;
}

.summary-tile p {
  margin: 7px 0 0;
  color: #9f9f9f;
  font-size: 9.5px;
  line-height: 1.4;
}

.gpa-tile {
  border-color: #e4e4e4;
  background: linear-gradient(145deg, #f9f9f9, #ffffff);
}

.transcript-panel {
  padding-bottom: 14px;
}

.transcript-panel-head {
  flex-wrap: wrap;
  gap: 12px;
}

.transcript-filter {
  display: flex;
  align-items: center;
  gap: 7px;
}

.transcript-filter .input {
  width: 210px;
  height: 35px;
  padding: 0 10px;
  border: 1px solid #e4e4e4;
  border-radius: 9px;
  color: #5a5a5a;
  background: #ffffff;
  font-size: 11.5px;
}

.transcript-filter .input:focus {
  outline: none;
  border-color: var(--primary);
  box-shadow: 0 0 0 3px rgba(108, 108, 108, 0.1);
}

.transcript-table-wrap {
  border: 1px solid #f1f1f1;
  border-radius: 12px;
}

.transcript-table th {
  white-space: nowrap;
}

.transcript-table td {
  vertical-align: middle;
}

.seq-col {
  width: 38px;
  color: #a5a5a5;
  text-align: center;
  font-size: 10.5px;
}

.semester-cell {
  white-space: nowrap;
  color: #6f6f6f;
  font-size: 10.5px;
}

.final-score {
  color: #535353;
  font-weight: 720;
}

.remark-cell {
  max-width: 180px;
  color: var(--muted);
  font-size: 10.5px;
  line-height: 1.5;
  overflow-wrap: anywhere;
}

.transcript-footer {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  padding: 12px 4px 0;
  color: #a4a4a4;
  font-size: 9.5px;
}

.transcript-empty {
  padding: 10px 0;
}

.spinning {
  animation: spin 0.8s linear infinite;
}

.grade-excellent { color: #6c6c6c; background: #f2f2f2; }
.grade-good { color: #8d8d8d; background: #f6f6f6; }
.grade-medium { color: #8e8e8e; background: #f7f7f7; }
.grade-pass { color: #747474; background: #f1f1f1; }
.grade-fail { color: #7c7c7c; background: #f4f4f4; }
.grade-none { color: #7b7b7b; background: #f5f5f5; }

@media (max-width: 1200px) {
  .transcript-summary {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

@media (max-width: 900px) {
  .transcript-banner {
    flex-direction: column;
    align-items: flex-start;
  }

  .banner-actions {
    justify-content: flex-start;
  }
}

@media (max-width: 640px) {
  .transcript-summary {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .transcript-panel-head {
    flex-direction: column;
    align-items: stretch;
  }

  .transcript-filter .input {
    flex: 1;
    width: auto;
  }

  .transcript-footer {
    flex-direction: column;
    gap: 4px;
  }
}

@media print {
  .transcript-page {
    gap: 10px;
  }

  .print-letterhead {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-bottom: 12px;
    border-bottom: 2px solid #222222;
  }

  .print-brand {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .print-mark {
    display: grid;
    place-items: center;
    width: 34px;
    height: 34px;
    border-radius: 7px;
    color: #ffffff;
    background: #222222;
    font-size: 18px;
    font-weight: 700;
  }

  .print-brand strong,
  .print-brand span {
    display: block;
  }

  .print-brand strong {
    font-size: 14px;
  }

  .print-brand span {
    margin-top: 2px;
    font-size: 8px;
    letter-spacing: 0.12em;
  }

  .print-date {
    text-align: right;
  }

  .print-date span,
  .print-date strong {
    display: block;
  }

  .print-date span {
    font-size: 9px;
  }

  .print-date strong {
    margin-top: 2px;
    font-size: 11px;
  }

  .transcript-banner {
    padding: 14px 16px;
    border: 0;
    background: #ffffff;
    box-shadow: none;
  }

  .banner-mark {
    width: 42px;
    height: 42px;
    border-radius: 50%;
    color: #222222;
    background: #f0f0f0;
    box-shadow: none;
  }

  .banner-copy h2 {
    font-size: 19px;
  }

  .transcript-summary {
    grid-template-columns: repeat(5, 1fr);
    gap: 6px;
  }

  .summary-tile {
    padding: 8px;
    box-shadow: none;
    break-inside: avoid;
  }

  .tile-icon {
    display: none;
  }

  .tile-value {
    font-size: 18px;
  }

  .summary-tile p {
    font-size: 8px;
  }

  .transcript-panel {
    padding: 0;
    border: 0;
    box-shadow: none;
  }

  .transcript-table-wrap {
    border: 1px solid #bbbbbb;
  }

  .transcript-table {
    font-size: 8.5px;
  }

  .transcript-table th,
  .transcript-table td {
    padding: 5px 5px;
  }

  .transcript-table th {
    white-space: normal;
  }

  .transcript-table thead {
    display: table-header-group;
  }

  .transcript-table tr {
    break-inside: avoid;
  }

  .transcript-footer {
    padding-top: 7px;
    color: #666666;
  }
}
</style>
