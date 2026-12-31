<template>
  <div class="admin-dashboard">
    <div v-if="loading" class="loading-block">
      <span class="spinner dark"></span>正在汇总全校教学数据…
    </div>

    <EmptyState v-else-if="error" title="数据加载失败" :description="error">
      <button class="btn btn-primary btn-sm" type="button" @click="load">重新加载</button>
    </EmptyState>

    <template v-else-if="dashboard">
      <section class="welcome-band">
        <div class="welcome-copy">
          <span class="welcome-tag"><Sparkles :size="14" />教务运行总览</span>
          <h2>教学数据已同步，<em>今日运行平稳</em></h2>
          <p>
            覆盖 {{ dashboard.majorCount }} 个专业、{{ dashboard.classCount }} 个班级与 {{ dashboard.courseCount }} 门课程，
            本学期共有 {{ dashboard.offeringCount }} 个教学班在线运行。
          </p>
          <div class="welcome-chips">
            <span><BadgeCheck :size="15" />已发布 {{ formatNumber(dashboard.publishedRecordCount) }} 条有效成绩</span>
            <span><Clock3 :size="15" />{{ formatNumber(dashboard.pendingOfferingCount) }} 个教学班待提交审核</span>
            <span><CircleAlert :size="15" />{{ formatNumber(dashboard.failCount) }} 条不及格记录</span>
          </div>
          <div class="btn-row">
            <RouterLink to="/admin/offerings" class="hero-link">
              <Layers :size="16" />管理教学班<ArrowRight :size="15" />
            </RouterLink>
            <RouterLink to="/admin/analytics" class="hero-link ghost">
              <ChartColumn :size="16" />查看质量分析
            </RouterLink>
          </div>
        </div>
        <div class="welcome-score">
          <span>全校平均成绩</span>
          <strong>{{ formatScore(dashboard.averageScore) }}</strong>
          <small>及格率 {{ formatPercent(dashboard.passRate) }}</small>
          <div class="score-track"><span :style="{ width: `${Math.min(100, Number(dashboard.passRate || 0))}%` }"></span></div>
          <p>基于已发布成绩统计</p>
        </div>
        <div class="band-orb orb-a"></div>
        <div class="band-orb orb-b"></div>
      </section>

      <div class="stats-grid">
        <StatCard label="在校学生" :value="formatNumber(dashboard.studentCount)" hint="覆盖全部本科专业" badge="全量" :icon="GraduationCap" tone="blue" />
        <StatCard label="授课教师" :value="formatNumber(dashboard.teacherCount)" hint="承担教学任务" :icon="Users" tone="teal" />
        <StatCard label="开设课程" :value="formatNumber(dashboard.courseCount)" hint="课程库在册课程" :icon="BookOpen" tone="violet" />
        <StatCard label="教学班" :value="formatNumber(dashboard.offeringCount)" hint="本学期运行中" :icon="Layers" tone="amber" />
      </div>

      <section class="quick-metrics">
        <div>
          <span class="metric-dot blue"></span>
          <p>专业设置</p>
          <strong>{{ formatNumber(dashboard.majorCount) }}<small>个</small></strong>
        </div>
        <div>
          <span class="metric-dot violet"></span>
          <p>行政班级</p>
          <strong>{{ formatNumber(dashboard.classCount) }}<small>个</small></strong>
        </div>
        <div>
          <span class="metric-dot teal"></span>
          <p>已发布成绩</p>
          <strong>{{ formatNumber(dashboard.publishedRecordCount) }}<small>条</small></strong>
        </div>
        <div>
          <span class="metric-dot rose"></span>
          <p>不及格记录</p>
          <strong>{{ formatNumber(dashboard.failCount) }}<small>条</small></strong>
        </div>
      </section>

      <div class="grid-2 chart-grid">
        <section class="panel">
          <div class="panel-head">
            <div>
              <h3 class="panel-title">专业学生规模</h3>
              <p class="panel-sub">各专业在册学生人数对比</p>
            </div>
            <span class="stat-badge">在册 {{ formatNumber(dashboard.studentCount) }} 人</span>
          </div>
          <div class="panel-body">
            <BaseChart v-if="dashboard.studentsByMajor?.length" :option="majorChart" :height="300" />
            <EmptyState v-else title="暂无专业数据" description="尚未创建专业或学生数据。" />
          </div>
        </section>

        <section class="panel">
          <div class="panel-head">
            <div>
              <h3 class="panel-title">教学班成绩状态</h3>
              <p class="panel-sub">草稿、待审核与已发布教学班占比</p>
            </div>
          </div>
          <div class="panel-body">
            <BaseChart v-if="dashboard.offeringStatus?.length" :option="statusChart" :height="300" />
            <EmptyState v-else title="暂无教学班数据" description="创建教学班后将在此展示成绩状态分布。" />
          </div>
        </section>
      </div>

      <section class="panel">
        <div class="panel-head">
          <div>
            <h3 class="panel-title">成绩等级分布</h3>
            <p class="panel-sub">已发布成绩按分数段统计，观察整体学情结构</p>
          </div>
          <div class="band-legend">
            <span v-for="(item, index) in dashboard.gradeDistribution || []" :key="item.name">
              <i :style="{ background: BAND_COLORS[item.name] || CHART_COLORS[index % CHART_COLORS.length] }"></i>
              {{ item.name }} {{ formatNumber(item.value) }}
            </span>
          </div>
        </div>
        <div class="panel-body">
          <BaseChart v-if="dashboard.gradeDistribution?.length" :option="distributionChart" :height="260" />
          <EmptyState v-else title="暂无成绩数据" description="发布成绩后将生成等级分布。" />
        </div>
      </section>

      <section class="panel">
        <div class="panel-head">
          <div>
            <h3 class="panel-title">最近教学班</h3>
            <p class="panel-sub">按创建时间展示的最新教学班与成绩进度</p>
          </div>
          <RouterLink to="/admin/offerings" class="btn btn-ghost btn-sm">查看全部<ArrowRight :size="15" /></RouterLink>
        </div>
        <div v-if="dashboard.recentOfferings?.length" class="table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>课程</th>
                <th>教学班</th>
                <th>授课教师</th>
                <th>学期</th>
                <th>成绩进度</th>
                <th>状态</th>
                <th>平均分</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in dashboard.recentOfferings" :key="item.id">
                <td>
                  <div class="cell-main">{{ item.courseName }}</div>
                  <div class="cell-sub">{{ item.courseCode }} · {{ item.category }}</div>
                </td>
                <td>
                  <div class="cell-main">{{ item.className }}</div>
                  <div class="cell-sub">{{ item.semester }}</div>
                </td>
                <td>{{ item.teacherName }}</td>
                <td>{{ shortSemester(item.semester) }}</td>
                <td>
                  <div class="progress-cell">
                    <div class="mini-progress"><span :style="{ width: progressWidth(item) }"></span></div>
                    <span>{{ item.gradedCount }}/{{ item.enrollmentCount }}</span>
                  </div>
                </td>
                <td><StatusBadge :status="item.gradeStatus" /></td>
                <td class="numeric strong">{{ formatScore(item.averageScore) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
        <EmptyState v-else title="暂无教学班" description="创建教学班后将在这里展示最新记录。" />
      </section>
    </template>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import {
  ArrowRight,
  BadgeCheck,
  BookOpen,
  ChartColumn,
  CircleAlert,
  Clock3,
  GraduationCap,
  Layers,
  Sparkles,
  Users,
} from 'lucide-vue-next'
import { adminApi } from '../../api'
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

const majorChart = computed(() => barOption(dashboard.value?.studentsByMajor || [], { horizontal: true, seriesName: '学生人数' }))
const statusChart = computed(() =>
  donutOption(dashboard.value?.offeringStatus || [], { seriesName: '教学班', colors: ['#b1b1b1', '#6c6c6c', '#a4a4a4'] }),
)
const distributionChart = computed(() => {
  const items = dashboard.value?.gradeDistribution || []
  return barOption(items, {
    seriesName: '成绩记录',
    colorList: items.map((item, index) => BAND_COLORS[item.name] || CHART_COLORS[index % CHART_COLORS.length]),
  })
})

function progressWidth(item) {
  if (!item.enrollmentCount) return '0%'
  return `${Math.min(100, (item.gradedCount / item.enrollmentCount) * 100)}%`
}

async function load() {
  loading.value = true
  error.value = ''
  try {
    dashboard.value = await adminApi.dashboard()
  } catch (err) {
    error.value = err.message || '无法获取教务总览数据'
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.admin-dashboard {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.welcome-band {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 30px;
  min-height: 230px;
  padding: 30px 34px;
  overflow: hidden;
  border-radius: var(--radius-lg);
  color: #ffffff;
  background:
    radial-gradient(circle at 13% 15%, rgba(140, 140, 140, 0.42), transparent 30%),
    radial-gradient(circle at 88% 110%, rgba(164, 164, 164, 0.35), transparent 36%),
    linear-gradient(118deg, #191919 0%, #292929 56%, #3a3a3a 100%);
  box-shadow: 0 24px 55px rgba(34, 34, 34, 0.24);
}

.band-orb {
  position: absolute;
  width: 210px;
  height: 210px;
  border-radius: 50%;
  border: 1px solid rgba(255, 255, 255, 0.09);
  pointer-events: none;
}

.orb-a {
  right: 20%;
  top: -125px;
}

.orb-b {
  right: -60px;
  bottom: -150px;
  width: 300px;
  height: 300px;
}

.welcome-copy {
  position: relative;
  z-index: 1;
  max-width: 720px;
}

.welcome-tag {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 9px;
  border-radius: 99px;
  color: #e2e2e2;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.1);
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.04em;
}

.welcome-copy h2 {
  margin-top: 16px;
  font-size: clamp(22px, 2.5vw, 31px);
  font-weight: 720;
  letter-spacing: -0.02em;
}

.welcome-copy h2 em {
  color: #d4d4d4;
  font-style: normal;
}

.welcome-copy > p {
  max-width: 660px;
  margin-top: 9px;
  color: #c6c6c6;
  font-size: 12.5px;
  line-height: 1.7;
}

.welcome-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 16px;
  margin-top: 17px;
  color: #e5e5e5;
  font-size: 11.5px;
}

.welcome-chips span {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.welcome-chips svg {
  color: #cdcdcd;
}

.hero-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 38px;
  margin-top: 20px;
  padding: 0 14px;
  border: 1px solid rgba(255, 255, 255, 0.18);
  border-radius: 10px;
  color: #ffffff;
  background: rgba(255, 255, 255, 0.13);
  font-size: 12px;
  font-weight: 650;
  transition: 0.18s ease;
}

.hero-link:hover {
  background: rgba(255, 255, 255, 0.21);
  transform: translateY(-1px);
}

.hero-link.ghost {
  margin-left: 7px;
  background: transparent;
}

.welcome-score {
  position: relative;
  z-index: 1;
  flex: 0 0 190px;
  padding: 20px;
  border-radius: 18px;
  border: 1px solid rgba(255, 255, 255, 0.14);
  background: rgba(20, 20, 20, 0.28);
  backdrop-filter: blur(8px);
}

.welcome-score > span {
  display: block;
  color: #bebebe;
  font-size: 11px;
}

.welcome-score strong {
  display: block;
  margin-top: 5px;
  font-size: 37px;
  font-weight: 750;
  letter-spacing: -0.04em;
  line-height: 1.1;
}

.welcome-score small {
  display: block;
  margin-top: 4px;
  color: #d3d3d3;
  font-size: 11px;
}

.score-track {
  height: 4px;
  margin-top: 15px;
  border-radius: 99px;
  background: rgba(255, 255, 255, 0.15);
  overflow: hidden;
}

.score-track span {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, #919191, #d4d4d4);
}

.welcome-score p {
  margin-top: 11px;
  color: #a0a0a0;
  font-size: 10px;
}

.quick-metrics {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
  padding: 16px 20px;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: #ffffff;
  box-shadow: var(--shadow-sm);
}

.quick-metrics > div {
  position: relative;
  padding-left: 15px;
}

.quick-metrics > div + div {
  border-left: 1px solid #f2f2f2;
}

.metric-dot {
  position: absolute;
  top: 5px;
  left: 0;
  width: 6px;
  height: 6px;
  border-radius: 50%;
}

.metric-dot.blue { background: #787878; }
.metric-dot.violet { background: #7b7b7b; }
.metric-dot.teal { background: #a4a4a4; }
.metric-dot.rose { background: #858585; }

.quick-metrics p {
  color: var(--muted);
  font-size: 11px;
}

.quick-metrics strong {
  display: block;
  margin-top: 2px;
  color: var(--ink);
  font-size: 21px;
  letter-spacing: -0.02em;
}

.quick-metrics small {
  margin-left: 4px;
  color: var(--muted);
  font-size: 10px;
  font-weight: 400;
}

.chart-grid {
  margin-top: 0;
}

.band-legend {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 6px 12px;
  color: var(--muted);
  font-size: 10.5px;
}

.band-legend span {
  display: inline-flex;
  align-items: center;
  gap: 5px;
}

.band-legend i {
  width: 7px;
  height: 7px;
  border-radius: 50%;
}

.band-legend + * {
  margin-top: 0;
}

@media (max-width: 1100px) {
  .welcome-band {
    flex-direction: column;
    align-items: flex-start;
  }

  .welcome-score {
    flex-basis: auto;
    width: 100%;
    max-width: 260px;
  }
}

@media (max-width: 800px) {
  .welcome-band {
    padding: 24px;
  }

  .quick-metrics {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    row-gap: 16px;
  }

  .quick-metrics > div:nth-child(3) {
    border-left: 0;
  }
}

@media (max-width: 540px) {
  .welcome-chips {
    flex-direction: column;
    align-items: flex-start;
    gap: 7px;
  }

  .hero-link.ghost {
    margin-left: 0;
  }

  .band-legend {
    justify-content: flex-start;
  }
}
</style>
