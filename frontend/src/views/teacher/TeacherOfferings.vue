<template>
  <div class="teacher-offerings-page">
    <div class="page-topline">
      <p class="meta">
        <Layers :size="16" />
        查看本人承担的课程教学班，按状态推进成绩录入与提交
      </p>
      <button class="btn btn-ghost btn-sm" type="button" :disabled="loading" @click="loadOfferings">
        <RefreshCw :size="15" :class="{ spinning: loading }" />刷新
      </button>
    </div>

    <section class="list-toolbar">
      <div class="status-tabs">
        <button
          v-for="tab in statusTabs"
          :key="tab.value"
          class="status-tab"
          :class="{ active: filter.gradeStatus === tab.value }"
          type="button"
          @click="filter.gradeStatus = tab.value"
        >
          {{ tab.label }}
          <span>{{ tab.count }}</span>
        </button>
      </div>
      <div class="toolbar-filters">
        <div class="search-box compact-search">
          <Search :size="15" />
          <input v-model="filter.keyword" class="input" placeholder="课程 / 班级" />
        </div>
        <select v-model="filter.semester" class="input semester-select">
          <option value="">全部学期</option>
          <option v-for="semester in semesters" :key="semester" :value="semester">{{ semesterLabel(semester) }}</option>
        </select>
      </div>
    </section>

    <div v-if="loading" class="loading-block panel"><span class="spinner dark"></span>正在加载我的教学班…</div>
    <EmptyState
      v-else-if="!offerings.length"
      title="还没有教学班"
      description="教务管理员创建教学班后，你可以在工作台开始录入成绩。"
    />
    <EmptyState
      v-else-if="!filteredOfferings.length"
      title="没有符合条件的教学班"
      description="调整状态、学期或关键词后重试。"
    />
    <section v-else class="offering-grid">
      <article v-for="item in filteredOfferings" :key="item.id" class="offering-card" :class="item.gradeStatus.toLowerCase()">
        <div class="card-banner">
          <span class="soft-chip" :class="CATEGORY_TONES[item.category] || ''">{{ item.category }}</span>
          <StatusBadge :status="item.gradeStatus" />
        </div>

        <div class="course-title">
          <div class="course-code">{{ item.courseCode }} · {{ formatNumber(item.credits, 1) }} 学分</div>
          <h3>{{ item.courseName }}</h3>
          <p>
            <GraduationCap :size="14" />
            {{ item.className }} · {{ item.majorName }}
          </p>
        </div>

        <div class="info-grid">
          <div>
            <span>教学学期</span>
            <strong>{{ semesterLabel(item.semester) }}</strong>
          </div>
          <div>
            <span>上课时间</span>
            <strong>{{ item.schedule || '未排课' }}</strong>
          </div>
          <div>
            <span>上课地点</span>
            <strong>{{ item.location || '未安排' }}</strong>
          </div>
          <div>
            <span>选课人数 / 容量</span>
            <strong>{{ item.enrollmentCount }} / {{ item.capacity }}</strong>
          </div>
        </div>

        <div class="progress-block">
          <div class="progress-head">
            <span>成绩录入进度</span>
            <strong>{{ item.gradedCount }} / {{ item.enrollmentCount }} 人</strong>
          </div>
          <div class="progress-track">
            <span :style="{ width: `${progressPercent(item)}%` }"></span>
          </div>
          <div class="progress-foot">
            <span v-if="item.gradedCount < item.enrollmentCount">还有 {{ item.enrollmentCount - item.gradedCount }} 人未录成绩</span>
            <span v-else class="done-text"><CircleCheck :size="13" />成绩已全部录入</span>
            <span v-if="item.averageScore !== null">平均 {{ formatScore(item.averageScore) }} 分</span>
          </div>
        </div>

        <div class="card-footer">
          <span class="finish-note">
            <Clock3 :size="14" />平时占比 {{ Math.round(Number(item.regularWeight) * 100) }}%
          </span>
          <button class="btn btn-primary btn-sm" type="button" @click="openGrade(item)">
            <ClipboardPenLine :size="15" />{{ item.gradeStatus === 'DRAFT' ? '录入成绩' : '查看成绩' }}
          </button>
        </div>
      </article>
    </section>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import {
  CircleCheck,
  ClipboardPenLine,
  Clock3,
  GraduationCap,
  Layers,
  RefreshCw,
  Search,
} from 'lucide-vue-next'
import { teacherApi } from '../../api'
import { useToast } from '../../composables/useToast'
import { CATEGORY_TONES } from '../../utils/constants'
import { formatNumber, formatScore, semesterLabel } from '../../utils/format'
import EmptyState from '../../components/EmptyState.vue'
import StatusBadge from '../../components/StatusBadge.vue'

const router = useRouter()
const toast = useToast()

const loading = ref(true)
const offerings = ref([])
const filter = reactive({ gradeStatus: '', keyword: '', semester: '' })

const semesters = computed(() => {
  return [...new Set(offerings.value.map((item) => item.semester))].sort((a, b) => b.localeCompare(a))
})

const statusCounts = computed(() => {
  const counts = { DRAFT: 0, SUBMITTED: 0, PUBLISHED: 0 }
  offerings.value.forEach((item) => {
    if (counts[item.gradeStatus] !== undefined) counts[item.gradeStatus] += 1
  })
  return counts
})

const statusTabs = computed(() => [
  { value: '', label: '全部', count: offerings.value.length },
  { value: 'DRAFT', label: '成绩录入中', count: statusCounts.value.DRAFT },
  { value: 'SUBMITTED', label: '待审核', count: statusCounts.value.SUBMITTED },
  { value: 'PUBLISHED', label: '已发布', count: statusCounts.value.PUBLISHED },
])

const filteredOfferings = computed(() => {
  const keyword = filter.keyword.trim().toLowerCase()
  return offerings.value.filter((item) => {
    const matchesStatus = !filter.gradeStatus || item.gradeStatus === filter.gradeStatus
    const matchesSemester = !filter.semester || item.semester === filter.semester
    const matchesKeyword =
      !keyword ||
      [item.courseCode, item.courseName, item.className, item.majorName].some((value) =>
        (value || '').toLowerCase().includes(keyword),
      )
    return matchesStatus && matchesSemester && matchesKeyword
  })
})

async function loadOfferings() {
  loading.value = true
  try {
    offerings.value = (await teacherApi.offerings()) || []
  } catch (error) {
    toast.error(error.message || '教学班加载失败')
  } finally {
    loading.value = false
  }
}

function progressPercent(item) {
  if (!item.enrollmentCount) return 0
  return Math.round((item.gradedCount / item.enrollmentCount) * 100)
}

function openGrade(item) {
  router.push({ name: 'teacher-grades', params: { id: item.id } })
}

onMounted(loadOfferings)
</script>

<style scoped>
.teacher-offerings-page {
  display: flex;
  flex-direction: column;
}

.page-topline .meta {
  color: var(--muted);
}

.list-toolbar {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 14px;
  margin-bottom: 18px;
}

.status-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  padding: 4px;
  border: 1px solid var(--line);
  border-radius: 12px;
  background: #fff;
  box-shadow: var(--shadow-sm);
}

.status-tab {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 34px;
  padding: 0 12px;
  border-radius: 9px;
  color: var(--muted);
  background: transparent;
  font-size: 11.5px;
  font-weight: 600;
  transition: 0.16s ease;
}

.status-tab span {
  display: inline-grid;
  place-items: center;
  min-width: 19px;
  height: 19px;
  padding: 0 5px;
  border-radius: 7px;
  color: #738097;
  background: #f1f4fa;
  font-size: 10px;
}

.status-tab:hover {
  color: var(--ink);
  background: #f6f8fd;
}

.status-tab.active {
  color: #fff;
  background: var(--primary);
  box-shadow: 0 6px 14px rgba(47, 92, 246, 0.2);
}

.status-tab.active span {
  color: #fff;
  background: rgba(255, 255, 255, 0.22);
}

.toolbar-filters {
  display: flex;
  flex-wrap: wrap;
  gap: 9px;
}

.compact-search {
  width: 230px;
}

.semester-select {
  width: 210px;
  min-height: 38px;
  font-size: 12px;
}

.offering-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
}

.offering-card {
  display: flex;
  flex-direction: column;
  padding: 20px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: #fff;
  box-shadow: var(--shadow-sm);
  position: relative;
  overflow: hidden;
  transition: box-shadow 0.2s ease, transform 0.2s ease;
}

.offering-card::before {
  content: '';
  position: absolute;
  inset: 0 auto 0 0;
  width: 3px;
  background: var(--primary);
}

.offering-card.draft::before {
  background: #f0a020;
}

.offering-card.submitted::before {
  background: #3d6cf6;
}

.offering-card.published::before {
  background: #10a794;
}

.offering-card:hover {
  box-shadow: var(--shadow-md);
  transform: translateY(-2px);
}

.card-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.course-title {
  margin-top: 14px;
}

.course-code {
  color: var(--muted);
  font-size: 10.5px;
  letter-spacing: 0.02em;
}

.course-title h3 {
  margin: 5px 0 7px;
  color: var(--ink);
  font-size: 18px;
  font-weight: 720;
  letter-spacing: -0.015em;
}

.course-title p {
  display: flex;
  align-items: center;
  gap: 6px;
  margin: 0;
  color: #69778e;
  font-size: 11.5px;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  margin-top: 16px;
  padding: 14px;
  border-radius: 12px;
  background: #f8fafe;
  border: 1px solid #eef2f9;
}

.info-grid span {
  display: block;
  margin-bottom: 3px;
  color: var(--muted);
  font-size: 10px;
}

.info-grid strong {
  color: #324158;
  font-size: 11.5px;
  font-weight: 620;
  line-height: 1.45;
}

.progress-block {
  margin-top: 16px;
  padding-top: 14px;
  border-top: 1px dashed #e8edf5;
}

.progress-head,
.progress-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  color: var(--muted);
  font-size: 10.5px;
}

.progress-head strong {
  color: #3c4c65;
  font-weight: 650;
}

.progress-track {
  height: 7px;
  margin: 8px 0 8px;
  border-radius: 99px;
  background: #eef2f8;
  overflow: hidden;
}

.progress-track span {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, #3c6bff, #80b6ff);
  transition: width 0.35s ease;
}

.draft .progress-track span {
  background: linear-gradient(90deg, #f0a020, #ffce6a);
}

.published .progress-track span {
  background: linear-gradient(90deg, #0f9f8c, #69e0d1);
}

.done-text {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  color: #0a8877;
}

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  margin-top: 16px;
}

.finish-note {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  color: var(--muted);
  font-size: 10.5px;
}

.spinning {
  animation: spin 0.8s linear infinite;
}

@media (max-width: 1100px) {
  .offering-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 640px) {
  .list-toolbar {
    align-items: stretch;
  }

  .status-tabs {
    width: 100%;
  }

  .status-tab {
    flex: 1;
    justify-content: center;
  }

  .toolbar-filters {
    width: 100%;
  }

  .compact-search,
  .semester-select {
    flex: 1;
    width: auto;
    min-width: 140px;
  }

  .info-grid {
    grid-template-columns: 1fr;
  }

  .card-footer {
    align-items: flex-start;
    flex-direction: column;
  }
}
</style>
