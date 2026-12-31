<template>
  <div class="teacher-dashboard">
    <div v-if="loading" class="loading-block">
      <span class="spinner dark"></span>正在整理您的教学工作台…
    </div>

    <EmptyState v-else-if="error" title="工作台加载失败" :description="error">
      <button class="btn btn-primary btn-sm" type="button" @click="load">重新加载</button>
    </EmptyState>

    <template v-else-if="dashboard">
      <section class="teacher-hero">
        <div class="hero-main">
          <span class="hero-kicker"><Sparkles :size="14" />教学工作台</span>
          <h2>{{ teacherName }} 老师，您的教学数据已同步</h2>
          <p>本学期共承担 {{ dashboard.offeringCount }} 个教学班，覆盖 {{ dashboard.studentCount }} 名学生。请及时录入并核对成绩，提交教务审核。</p>
          <div class="hero-actions">
            <RouterLink to="/teacher/offerings" class="hero-action primary">
              <ClipboardPenLine :size="16" />开始成绩录入<ArrowRight :size="15" />
            </RouterLink>
            <RouterLink to="/teacher/offerings" class="hero-action">查看我的教学班</RouterLink>
          </div>
        </div>
        <div class="completion-ring" :style="{ '--progress': completionPercent }">
          <div class="ring-inner">
            <strong>{{ completionPercent }}<small>%</small></strong>
            <span>成绩录入进度</span>
          </div>
        </div>
        <div class="hero-grid"></div>
      </section>

      <div class="stats-grid">
        <StatCard label="授课教学班" :value="formatNumber(dashboard.offeringCount)" hint="本学期承担的教学任务" :icon="ClipboardList" tone="blue" />
        <StatCard label="覆盖学生" :value="formatNumber(dashboard.studentCount)" hint="教学班总人数" :icon="UsersRound" tone="teal" />
        <StatCard label="已评成绩" :value="formatNumber(dashboard.gradedCount)" hint="已生成总评的记录" badge="已评分" :icon="BadgeCheck" tone="violet" />
        <StatCard label="待完成成绩" :value="formatNumber(dashboard.missingCount)" hint="仍需录入或提交" :icon="Clock3" tone="amber" />
      </div>

      <section class="workflow-strip">
        <div class="workflow-intro">
          <span>成绩流程</span>
          <strong>草稿 → 提交审核 → 教务发布</strong>
        </div>
        <div class="workflow-state draft">
          <span class="state-count">{{ formatNumber(dashboard.draftCount) }}</span>
          <p>草稿教学班</p>
          <small>仍需录入成绩</small>
        </div>
        <div class="workflow-state submitted">
          <span class="state-count">{{ formatNumber(dashboard.submittedCount) }}</span>
          <p>待审核</p>
          <small>已提交教务处</small>
        </div>
        <div class="workflow-state published">
          <span class="state-count">{{ formatNumber(dashboard.publishedCount) }}</span>
          <p>已发布</p>
          <small>学生可查看成绩</small>
        </div>
        <div class="workflow-stat">
          <span>平均分</span>
          <strong>{{ formatScore(dashboard.averageScore) }}</strong>
          <small>及格率 {{ formatPercent(dashboard.passRate) }}</small>
        </div>
      </section>

      <div class="grid-2 even">
        <section class="panel">
          <div class="panel-head">
            <div>
              <h3 class="panel-title">成绩分数段</h3>
              <p class="panel-sub">已评分记录的成绩结构</p>
            </div>
          </div>
          <div class="panel-body">
            <BaseChart v-if="dashboard.scoreDistribution?.length" :option="scoreChart" :height="270" />
            <EmptyState v-else title="暂无成绩分布" description="录入并提交成绩后将生成分布图。" />
          </div>
        </section>

        <section class="panel">
          <div class="panel-head">
            <div>
              <h3 class="panel-title">教学班状态</h3>
              <p class="panel-sub">当前各流程状态的教学班数量</p>
            </div>
          </div>
          <div class="panel-body">
            <BaseChart v-if="dashboard.statusDistribution?.length" :option="statusChart" :height="270" />
            <EmptyState v-else title="暂无教学班" description="学校分配教学任务后将在这里显示。" />
          </div>
        </section>
      </div>

      <section class="panel">
        <div class="panel-head">
          <div>
            <h3 class="panel-title">最近教学班</h3>
            <p class="panel-sub">点击“录入成绩”进入成绩登记与提交页面</p>
          </div>
          <RouterLink to="/teacher/offerings" class="btn btn-ghost btn-sm">全部教学班<ArrowRight :size="15" /></RouterLink>
        </div>
        <div v-if="dashboard.recentOfferings?.length" class="table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>课程 / 教学班</th>
                <th>班级</th>
                <th>学期</th>
                <th>成绩进度</th>
                <th>平均分</th>
                <th>状态</th>
                <th class="center">操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in dashboard.recentOfferings" :key="item.id">
                <td>
                  <div class="cell-main">{{ item.courseName }}</div>
                  <div class="cell-sub">{{ item.courseCode }} · {{ item.className }}</div>
                </td>
                <td>{{ item.className }}</td>
                <td>{{ shortSemester(item.semester) }}</td>
                <td>
                  <div class="progress-cell">
                    <div class="mini-progress"><span :style="{ width: progressWidth(item) }"></span></div>
                    <span>{{ item.gradedCount }}/{{ item.enrollmentCount }}</span>
                  </div>
                </td>
                <td class="numeric strong">{{ formatScore(item.averageScore) }}</td>
                <td><StatusBadge :status="item.gradeStatus" /></td>
                <td class="center">
                  <RouterLink :to="`/teacher/offerings/${item.id}/grades`" class="link-action">
                    录入成绩<ChevronRight :size="14" />
                  </RouterLink>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <EmptyState v-else title="暂无教学班" description="学校分配教学任务后将在这里显示。" />
      </section>
    </template>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import {
  ArrowRight,
  BadgeCheck,
  ChevronRight,
  ClipboardList,
  ClipboardPenLine,
  Clock3,
  Sparkles,
  UsersRound,
} from 'lucide-vue-next'
import { teacherApi } from '../../api'
import { auth } from '../../stores/auth'
import StatCard from '../../components/StatCard.vue'
import StatusBadge from '../../components/StatusBadge.vue'
import BaseChart from '../../components/BaseChart.vue'
import EmptyState from '../../components/EmptyState.vue'
import { BAND_COLORS, CHART_COLORS } from '../../utils/constants'
import { formatNumber, formatPercent, formatScore, shortSemester } from '../../utils/format'
import { barOption, donutOption } from '../../utils/charts'

const loading = ref(true)
const error = ref('')
const dashboard = ref(null)

const teacherName = computed(() => auth.user?.realName || auth.user?.username || '老师')
const totalRecords = computed(() => Number(dashboard.value?.gradedCount || 0) + Number(dashboard.value?.missingCount || 0))
const completionPercent = computed(() => {
  if (!totalRecords.value) return 0
  return Math.round((Number(dashboard.value.gradedCount || 0) / totalRecords.value) * 100)
})

const scoreChart = computed(() => {
  const items = dashboard.value?.scoreDistribution || []
  return barOption(items, {
    seriesName: '记录数',
    colorList: items.map((item, index) => BAND_COLORS[item.name] || CHART_COLORS[index % CHART_COLORS.length]),
  })
})
const statusChart = computed(() =>
  donutOption(dashboard.value?.statusDistribution || [], { seriesName: '教学班', colors: ['#b1b1b1', '#6c6c6c', '#a4a4a4'] }),
)

function progressWidth(item) {
  if (!item.enrollmentCount) return '0%'
  return `${Math.min(100, (item.gradedCount / item.enrollmentCount) * 100)}%`
}

async function load() {
  loading.value = true
  error.value = ''
  try {
    dashboard.value = await teacherApi.dashboard()
  } catch (err) {
    error.value = err.message || '无法获取教师工作台数据'
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.teacher-dashboard {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.teacher-hero {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 30px;
  padding: 30px 34px;
  overflow: hidden;
  border-radius: var(--radius-lg);
  color: #ffffff;
  background:
    radial-gradient(circle at 80% 0%, rgba(171, 171, 171, 0.35), transparent 34%),
    linear-gradient(120deg, #212121 0%, #353535 100%);
  box-shadow: 0 22px 50px rgba(37, 37, 37, 0.23);
}

.hero-grid {
  position: absolute;
  inset: 0;
  opacity: 0.14;
  background-image: linear-gradient(rgba(255, 255, 255, 0.25) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.25) 1px, transparent 1px);
  background-size: 42px 42px;
  mask-image: linear-gradient(90deg, transparent 25%, #000000 100%);
  pointer-events: none;
}

.hero-main {
  position: relative;
  z-index: 1;
  max-width: 720px;
}

.hero-kicker {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 9px;
  border-radius: 99px;
  color: #e5e5e5;
  background: rgba(255, 255, 255, 0.1);
  font-size: 11px;
  font-weight: 600;
}

.hero-main h2 {
  margin-top: 15px;
  font-size: clamp(22px, 2.4vw, 30px);
  letter-spacing: -0.02em;
}

.hero-main p {
  max-width: 620px;
  margin-top: 9px;
  color: #c9c9c9;
  font-size: 12.5px;
  line-height: 1.75;
}

.hero-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 9px;
  margin-top: 20px;
}

.hero-action {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 38px;
  padding: 0 14px;
  border-radius: 10px;
  border: 1px solid rgba(255, 255, 255, 0.16);
  color: #f6f6f6;
  background: transparent;
  font-size: 12px;
  font-weight: 600;
  transition: 0.18s ease;
}

.hero-action.primary {
  color: #282828;
  background: #ededed;
  border-color: transparent;
}

.hero-action:hover {
  transform: translateY(-1px);
  background: rgba(255, 255, 255, 0.13);
}

.hero-action.primary:hover {
  background: #fafafa;
}

.completion-ring {
  position: relative;
  z-index: 1;
  display: grid;
  place-items: center;
  flex: 0 0 162px;
  width: 162px;
  height: 162px;
  border-radius: 50%;
  background: conic-gradient(#cfcfcf calc(var(--progress) * 1%), rgba(255, 255, 255, 0.15) 0);
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.15);
}

.ring-inner {
  display: grid;
  place-items: center;
  width: 132px;
  height: 132px;
  border-radius: 50%;
  background: #313131;
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.09);
}

.ring-inner strong {
  font-size: 32px;
  line-height: 1;
  letter-spacing: -0.03em;
}

.ring-inner strong small {
  font-size: 14px;
  font-weight: 500;
}

.ring-inner span {
  margin-top: 5px;
  color: #bfbfbf;
  font-size: 10.5px;
}

.workflow-strip {
  display: grid;
  grid-template-columns: 1.3fr repeat(3, 0.7fr) 0.9fr;
  align-items: stretch;
  padding: 16px 20px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: #ffffff;
  box-shadow: var(--shadow-sm);
}

.workflow-intro {
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 5px;
  padding-right: 18px;
}

.workflow-intro span {
  color: var(--muted);
  font-size: 11px;
}

.workflow-intro strong {
  color: var(--ink);
  font-size: 12.5px;
}

.workflow-state,
.workflow-stat {
  padding: 2px 16px;
  border-left: 1px solid #f2f2f2;
}

.state-count {
  font-size: 21px;
  font-weight: 700;
  color: var(--ink);
  line-height: 1.2;
}

.workflow-state.draft .state-count { color: #9b9b9b; }
.workflow-state.submitted .state-count { color: var(--primary); }
.workflow-state.published .state-count { color: #8d8d8d; }

.workflow-state p,
.workflow-stat > span {
  margin-top: 3px;
  color: var(--ink);
  font-size: 12px;
  font-weight: 600;
}

.workflow-state small,
.workflow-stat small {
  display: block;
  margin-top: 2px;
  color: var(--muted);
  font-size: 10px;
}

.workflow-stat strong {
  display: block;
  margin-top: 2px;
  color: var(--ink);
  font-size: 21px;
  line-height: 1.2;
}

.link-action {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  color: var(--primary);
  font-size: 11.5px;
  font-weight: 650;
}

.link-action:hover {
  color: var(--primary-deep);
}

@media (max-width: 1150px) {
  .workflow-strip {
    grid-template-columns: repeat(3, 1fr);
    row-gap: 16px;
  }

  .workflow-intro {
    grid-column: 1 / -1;
    padding-right: 0;
  }

  .workflow-state.draft,
  .workflow-stat {
    border-left: 0;
  }
}

@media (max-width: 800px) {
  .teacher-hero {
    flex-direction: column;
    align-items: flex-start;
    padding: 24px;
  }

  .completion-ring {
    width: 132px;
    height: 132px;
    flex-basis: 132px;
  }

  .completion-ring .ring-inner {
    width: 106px;
    height: 106px;
  }
}

@media (max-width: 540px) {
  .workflow-strip {
    grid-template-columns: 1fr;
  }

  .workflow-state,
  .workflow-stat {
    padding: 12px 0 0;
    border-left: 0;
    border-top: 1px solid #f2f2f2;
  }
}
</style>
