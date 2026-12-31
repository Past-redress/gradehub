<template>
  <div class="student-dashboard">
    <div v-if="loading" class="loading-block">
      <span class="spinner dark"></span>正在生成您的学业概览…
    </div>

    <EmptyState v-else-if="error" title="学业概览加载失败" :description="error">
      <button class="btn btn-primary btn-sm" type="button" @click="load">重新加载</button>
    </EmptyState>

    <template v-else-if="dashboard">
      <section class="student-hero">
        <div class="student-intro">
          <span class="hero-kicker"><Sparkles :size="14" />我的学业空间</span>
          <h2>{{ greeting }}，{{ profile.name || auth.user?.realName }}同学</h2>
          <p>
            {{ profile.majorName }} · {{ profile.className }} · {{ profile.gradeYear }} 级
            <template v-if="profile.enrollmentYear"> · {{ profile.enrollmentYear }} 年入学</template>
          </p>
          <div class="hero-actions">
            <RouterLink to="/student/transcript" class="hero-action primary">
              <FileText :size="16" />查看完整成绩单<ArrowRight :size="15" />
            </RouterLink>
            <RouterLink to="/student/analytics" class="hero-action"><Activity :size="16" />学业分析</RouterLink>
          </div>
        </div>
        <div class="gpa-panel">
          <span class="gpa-label">累计平均绩点</span>
          <strong>{{ formatGpa(summary.gpa) }}</strong>
          <div class="gpa-scale">
            <span :style="{ width: `${Math.min(100, (Number(summary.gpa || 0) / 5) * 100)}%` }"></span>
          </div>
          <div class="gpa-foot">
            <span>平均分 {{ formatScore(summary.averageScore) }}</span>
            <span>及格率 {{ formatPercent(summary.passRate) }}</span>
          </div>
        </div>
        <div class="hero-shape shape-one"></div>
        <div class="hero-shape shape-two"></div>
      </section>

      <div class="stats-grid">
        <StatCard label="累计绩点" :value="formatGpa(summary.gpa)" hint="按学分加权计算" :icon="Award" tone="blue" />
        <StatCard label="平均成绩" :value="formatScore(summary.averageScore)" hint="已发布课程平均分" :icon="TrendingUp" tone="teal" />
        <StatCard label="已获学分" :value="formatNumber(summary.creditsEarned, 1)" :hint="`已评分课程共 ${formatNumber(summary.totalCredits, 1)} 学分`" :icon="GraduationCap" tone="violet" />
        <StatCard label="不及格课程" :value="formatNumber(summary.failedCount)" hint="需重点关注与重修" :icon="TriangleAlert" tone="rose" />
      </div>

      <div class="grid-2 chart-grid">
        <section class="panel">
          <div class="panel-head">
            <div>
              <h3 class="panel-title">学期绩点趋势</h3>
              <p class="panel-sub">观察各学期平均绩点的变化曲线</p>
            </div>
            <span class="trend-chip"><TrendingUp :size="14" />持续积累</span>
          </div>
          <div class="panel-body">
            <BaseChart v-if="dashboard.gpaTrend?.length" :option="gpaChart" :height="290" />
            <EmptyState v-else title="暂无绩点趋势" description="发布成绩后将按学期生成趋势。" />
          </div>
        </section>

        <section class="panel">
          <div class="panel-head">
            <div>
              <h3 class="panel-title">成绩等级分布</h3>
              <p class="panel-sub">已发布课程的各等级数量</p>
            </div>
          </div>
          <div class="panel-body">
            <BaseChart v-if="dashboard.gradeDistribution?.length" :option="distributionChart" :height="290" />
            <EmptyState v-else title="暂无成绩分布" description="等待本学期成绩发布后查看。" />
          </div>
        </section>
      </div>

      <section class="panel">
        <div class="panel-head">
          <div>
            <h3 class="panel-title">最新成绩记录</h3>
            <p class="panel-sub">仅展示已由教务处正式发布的课程成绩</p>
          </div>
          <RouterLink to="/student/transcript" class="btn btn-ghost btn-sm">完整成绩单<ArrowRight :size="15" /></RouterLink>
        </div>
        <div v-if="dashboard.recentRecords?.length" class="table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>课程</th>
                <th>学分</th>
                <th>教师</th>
                <th>学期</th>
                <th class="numeric">总评</th>
                <th class="numeric">绩点</th>
                <th>等级</th>
                <th>备注</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in dashboard.recentRecords" :key="item.id">
                <td>
                  <div class="cell-main">{{ item.courseName }}</div>
                  <div class="cell-sub">{{ item.courseCode }} · {{ item.category }}</div>
                </td>
                <td>{{ formatNumber(item.credits, 1) }}</td>
                <td>{{ item.teacherName }}</td>
                <td>{{ shortSemester(item.semester) }}</td>
                <td class="numeric"><strong>{{ formatScore(item.finalScore) }}</strong></td>
                <td class="numeric">{{ formatGpa(item.gradePoint) }}</td>
                <td><span class="letter-grade" :class="`grade-${gradeTone(item.letterGrade)}`">{{ item.letterGrade || '—' }}</span></td>
                <td class="cell-sub">{{ item.remark || '—' }}</td>
              </tr>
            </tbody>
          </table>
        </div>
        <EmptyState v-else title="暂无已发布成绩" description="成绩经教务发布后会在这里显示。" />
      </section>
    </template>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { Activity, ArrowRight, Award, FileText, GraduationCap, Sparkles, TrendingUp, TriangleAlert } from 'lucide-vue-next'
import { studentApi } from '../../api'
import { auth } from '../../stores/auth'
import StatCard from '../../components/StatCard.vue'
import BaseChart from '../../components/BaseChart.vue'
import EmptyState from '../../components/EmptyState.vue'
import { BAND_COLORS, CHART_COLORS } from '../../utils/constants'
import { formatGpa, formatNumber, formatPercent, formatScore, shortSemester } from '../../utils/format'
import { barOption, lineOption } from '../../utils/charts'

const loading = ref(true)
const error = ref('')
const dashboard = ref(null)

const profile = computed(() => dashboard.value?.student || {})
const summary = computed(() => dashboard.value?.summary || {})
const greeting = computed(() => {
  const hour = new Date().getHours()
  if (hour < 6) return '夜深了'
  if (hour < 11) return '早上好'
  if (hour < 14) return '中午好'
  if (hour < 18) return '下午好'
  return '晚上好'
})

const gpaChart = computed(() => lineOption(dashboard.value?.gpaTrend || [], { seriesName: '学期绩点', yMin: 0, yMax: 5 }))
const distributionChart = computed(() => {
  const items = dashboard.value?.gradeDistribution || []
  return barOption(items, {
    seriesName: '课程数',
    colorList: items.map((item, index) => BAND_COLORS[item.name] || CHART_COLORS[index % CHART_COLORS.length]),
  })
})

function gradeTone(letter) {
  if (!letter) return 'none'
  if (letter.startsWith('A')) return 'excellent'
  if (letter.startsWith('B')) return 'good'
  if (letter.startsWith('C')) return 'medium'
  if (letter === 'D') return 'pass'
  return 'fail'
}

async function load() {
  loading.value = true
  error.value = ''
  try {
    dashboard.value = await studentApi.dashboard()
  } catch (err) {
    error.value = err.message || '无法获取学业数据'
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.student-dashboard {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.student-hero {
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
    radial-gradient(circle at 78% 20%, rgba(132, 132, 132, 0.34), transparent 31%),
    radial-gradient(circle at 20% 120%, rgba(160, 160, 160, 0.32), transparent 34%),
    linear-gradient(118deg, #1d1d1d 0%, #393939 100%);
  box-shadow: 0 23px 55px rgba(40, 40, 40, 0.25);
}

.student-intro {
  position: relative;
  z-index: 1;
  max-width: 680px;
}

.hero-kicker {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 9px;
  border-radius: 99px;
  color: #e1e1e1;
  background: rgba(255, 255, 255, 0.1);
  font-size: 11px;
  font-weight: 600;
}

.student-intro h2 {
  margin-top: 15px;
  font-size: clamp(23px, 2.5vw, 31px);
  letter-spacing: -0.02em;
}

.student-intro p {
  margin-top: 8px;
  color: #c8c8c8;
  font-size: 12.5px;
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
  color: #f3f3f3;
  font-size: 12px;
  font-weight: 600;
  transition: 0.18s ease;
}

.hero-action.primary {
  color: #313131;
  background: #f1f1f1;
  border-color: transparent;
}

.hero-action:hover {
  transform: translateY(-1px);
  background: rgba(255, 255, 255, 0.13);
}

.hero-action.primary:hover {
  background: #ffffff;
}

.gpa-panel {
  position: relative;
  z-index: 1;
  flex: 0 0 210px;
  padding: 19px 20px;
  border: 1px solid rgba(255, 255, 255, 0.14);
  border-radius: 18px;
  background: rgba(24, 24, 24, 0.32);
  backdrop-filter: blur(8px);
}

.gpa-label {
  color: #c6c6c6;
  font-size: 11px;
}

.gpa-panel > strong {
  display: block;
  margin-top: 3px;
  font-size: 39px;
  font-weight: 750;
  line-height: 1.15;
  letter-spacing: -0.04em;
}

.gpa-scale {
  height: 4px;
  margin-top: 10px;
  border-radius: 99px;
  background: rgba(255, 255, 255, 0.15);
  overflow: hidden;
}

.gpa-scale span {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, #a0a0a0, #d7d7d7);
}

.gpa-foot {
  display: flex;
  justify-content: space-between;
  gap: 8px;
  margin-top: 11px;
  color: #bebebe;
  font-size: 10px;
}

.hero-shape {
  position: absolute;
  border-radius: 50%;
  border: 1px solid rgba(255, 255, 255, 0.09);
  pointer-events: none;
}

.shape-one {
  top: -130px;
  right: 24%;
  width: 260px;
  height: 260px;
}

.shape-two {
  right: -80px;
  bottom: -160px;
  width: 340px;
  height: 340px;
}

.chart-grid {
  margin-top: 0;
}

.trend-chip {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 4px 8px;
  border-radius: 99px;
  color: #8d8d8d;
  background: var(--teal-soft);
  font-size: 10px;
  font-weight: 600;
}

.grade-excellent { color: #6c6c6c; background: #f2f2f2; }
.grade-good { color: #8d8d8d; background: #f6f6f6; }
.grade-medium { color: #8e8e8e; background: #f7f7f7; }
.grade-pass { color: #747474; background: #f1f1f1; }
.grade-fail { color: #7c7c7c; background: #f4f4f4; }
.grade-none { color: #7b7b7b; background: #f5f5f5; }

@media (max-width: 1000px) {
  .student-hero {
    flex-direction: column;
    align-items: flex-start;
    padding: 24px;
  }

  .gpa-panel {
    flex-basis: auto;
    width: 100%;
    max-width: 280px;
  }
}
</style>
