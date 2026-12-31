<template>
  <div class="student-analytics">
    <div v-if="loading" class="loading-block"><span class="spinner dark"></span>正在生成学业分析…</div>

    <EmptyState v-else-if="error" title="学业分析加载失败" :description="error">
      <button class="btn btn-primary btn-sm" type="button" @click="load">重新加载</button>
    </EmptyState>

    <template v-else-if="analytics">
      <section class="insight-hero">
        <div class="hero-copy">
          <span class="hero-eyebrow"><Sparkles :size="14" />学业画像</span>
          <h2>{{ insightTitle }}</h2>
          <p>{{ insightText }}</p>

          <div class="hero-metrics">
            <div>
              <span>平均成绩</span>
              <strong>{{ formatScore(summary.averageScore) }}</strong>
            </div>
            <div>
              <span>已获学分</span>
              <strong>{{ formatNumber(summary.creditsEarned, 1) }}<small> / {{ formatNumber(summary.totalCredits, 1) }}</small></strong>
            </div>
            <div>
              <span>修读课程</span>
              <strong>{{ formatNumber(summary.courseCount) }}</strong>
            </div>
            <div>
              <span>及格率</span>
              <strong>{{ formatPercent(summary.passRate) }}</strong>
            </div>
          </div>

          <div class="hero-actions">
            <RouterLink to="/student/transcript" class="hero-action">
              <FileText :size="15" />查看完整成绩单<ArrowRight :size="14" />
            </RouterLink>
            <span class="hero-note">仅基于教务已发布成绩</span>
          </div>
        </div>

        <div class="gpa-panel">
          <div class="gpa-ring" :style="{ '--ring': ringPercent }">
            <div class="gpa-ring-inner">
              <strong>{{ formatGpa(summary.gpa) }}</strong>
              <span>累计平均绩点</span>
            </div>
          </div>
          <div class="gpa-foot">
            <span>满分 5.0</span>
            <span>{{ gpaStanding }}</span>
          </div>
        </div>

        <div class="hero-orbit orbit-one"></div>
        <div class="hero-orbit orbit-two"></div>
      </section>

      <div class="analytics-grid chart-grid">
        <section class="panel">
          <div class="panel-head">
            <div>
              <h3 class="panel-title">学期绩点趋势</h3>
              <p class="panel-sub">按学期加权计算，观察学习状态的变化轨迹</p>
            </div>
            <span class="soft-chip blue">GPA / 5.0</span>
          </div>
          <div class="panel-body">
            <BaseChart v-if="trendItems.length" :option="trendOption" :height="300" />
            <EmptyState v-else title="暂无绩点趋势" description="有待发布成绩后，将按学期生成趋势曲线。" />
          </div>
        </section>

        <section class="panel">
          <div class="panel-head">
            <div>
              <h3 class="panel-title">成绩等级分布</h3>
              <p class="panel-sub">已发布课程的五个等级构成</p>
            </div>
            <span class="soft-chip teal">共 {{ formatNumber(summary.courseCount) }} 门</span>
          </div>
          <div class="panel-body">
            <BaseChart v-if="distributionItems.length" :option="distributionOption" :height="300" />
            <EmptyState v-else title="暂无等级分布" description="成绩发布后会在这里生成等级构成。" />
          </div>
        </section>
      </div>

      <section class="panel category-panel">
        <div class="panel-head">
          <div>
            <h3 class="panel-title">课程性质表现</h3>
            <p class="panel-sub">比较不同课程性质下的课程数、学分、平均分与绩点</p>
          </div>
          <span class="soft-chip">按课程性质汇总</span>
        </div>
        <div v-if="categoryStats.length" class="category-grid">
          <article
            v-for="item in categoryStats"
            :key="item.name"
            class="category-card"
            :class="categoryTone(item.name)"
          >
            <div class="category-head">
              <span class="category-name">{{ item.name }}</span>
              <span class="category-count">{{ item.courseCount }} 门课程</span>
            </div>
            <div class="category-main">
              <strong>{{ formatScore(item.averageScore) }}</strong>
              <span>平均分</span>
            </div>
            <div class="category-bar">
              <span :style="{ width: scoreWidth(item.averageScore) }"></span>
            </div>
            <div class="category-foot">
              <span>学分 {{ formatNumber(item.credits, 1) }}</span>
              <span>绩点 {{ formatGpa(item.gpa) }}</span>
            </div>
          </article>
        </div>
        <EmptyState v-else title="暂无课程性质数据" description="成绩发布后将按必修、选修、实践等性质汇总。" />
      </section>

      <div class="analytics-grid course-grid">
        <section class="panel">
          <div class="panel-head">
            <div>
              <h3 class="panel-title"><Award :size="17" />优势课程</h3>
              <p class="panel-sub">按总评分数从高到低展示</p>
            </div>
            <span class="soft-chip teal">TOP 5</span>
          </div>
          <div v-if="topCourses.length" class="course-list">
            <article v-for="(course, index) in topCourses" :key="course.id" class="course-row">
              <span class="course-rank">{{ index + 1 }}</span>
              <div class="course-main">
                <div class="cell-main">{{ course.courseName }}</div>
                <div class="cell-sub">
                  {{ course.courseCode }} · {{ shortSemester(course.semester) }} · {{ course.teacherName }}
                </div>
              </div>
              <div class="course-result">
                <strong>{{ formatScore(course.finalScore) }}</strong>
                <span class="letter-grade" :class="`grade-${gradeTone(course.letterGrade)}`">{{ course.letterGrade || '—' }}</span>
              </div>
            </article>
          </div>
          <EmptyState v-else title="暂无课程表现" description="成绩发布后，这里会展示表现最好的课程。" />
        </section>

        <section class="panel">
          <div class="panel-head">
            <div>
              <h3 class="panel-title"><TriangleAlert :size="17" />需要关注</h3>
              <p class="panel-sub">按总评分数从低到高展示</p>
            </div>
            <span class="soft-chip rose">{{ summary.failedCount > 0 ? `${summary.failedCount} 门未通过` : '暂无不及格' }}</span>
          </div>
          <div v-if="weakCourses.length" class="course-list">
            <article v-for="(course, index) in weakCourses" :key="course.id" class="course-row">
              <span class="course-rank attention">{{ index + 1 }}</span>
              <div class="course-main">
                <div class="cell-main">{{ course.courseName }}</div>
                <div class="cell-sub">
                  {{ course.courseCode }} · {{ shortSemester(course.semester) }} · {{ course.teacherName }}
                </div>
              </div>
              <div class="course-result">
                <strong :class="{ danger: Number(course.finalScore) < 60 }">{{ formatScore(course.finalScore) }}</strong>
                <span class="letter-grade" :class="`grade-${gradeTone(course.letterGrade)}`">{{ course.letterGrade || '—' }}</span>
              </div>
            </article>
          </div>
          <EmptyState v-else title="暂无课程表现" description="成绩发布后，这里会展示相对薄弱的课程。" />
        </section>
      </div>

      <div class="inline-note">
        <Info :size="15" />
        <span>
          优势课程与需要关注列表均按已发布课程的总评分数排序；当已修课程不足 10 门时，两份列表可能出现部分重叠，请结合课程性质与学分综合判断。
        </span>
      </div>
    </template>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { ArrowRight, Award, FileText, Info, Sparkles, TriangleAlert } from 'lucide-vue-next'
import { studentApi } from '../../api'
import { BAND_COLORS, CATEGORY_TONES, CHART_COLORS } from '../../utils/constants'
import { formatGpa, formatNumber, formatPercent, formatScore, shortSemester } from '../../utils/format'
import { donutOption, lineOption } from '../../utils/charts'
import BaseChart from '../../components/BaseChart.vue'
import EmptyState from '../../components/EmptyState.vue'

const loading = ref(true)
const error = ref('')
const analytics = ref(null)

const summary = computed(() => analytics.value?.summary || {})
const categoryStats = computed(() => analytics.value?.categoryStats || [])
const topCourses = computed(() => analytics.value?.topCourses || [])
const weakCourses = computed(() => analytics.value?.weakCourses || [])
const trendItems = computed(() => analytics.value?.gpaTrend || [])
const distributionItems = computed(() =>
  (analytics.value?.gradeDistribution || []).filter((item) => Number(item.value) > 0),
)
const hasRecords = computed(() => Number(summary.value.courseCount || 0) > 0)

const trendOption = computed(() =>
  lineOption(trendItems.value, { seriesName: '学期绩点', yMin: 0, yMax: 5 }),
)
const distributionOption = computed(() =>
  donutOption(distributionItems.value, {
    colors: distributionItems.value.map((item, index) => BAND_COLORS[item.name] || CHART_COLORS[index % CHART_COLORS.length]),
  }),
)

const ringPercent = computed(() => {
  const gpa = Number(summary.value.gpa || 0)
  if (Number.isNaN(gpa)) return 0
  return Math.max(0, Math.min(100, Math.round((gpa / 5) * 100)))
})

const strongest = computed(() => topCourses.value[0] || null)
const gpaStanding = computed(() => {
  const gpa = Number(summary.value.gpa || 0)
  if (!hasRecords.value) return '等待成绩发布'
  if (gpa >= 3.5) return '学业表现优秀'
  if (gpa >= 2.5) return '学业状态良好'
  if (gpa >= 2.0) return '保持学习节奏'
  return '建议重点提升'
})

const insightTitle = computed(() => {
  if (!hasRecords.value) return '从第一门成绩开始，建立自己的学习轨迹'
  if (Number(summary.value.failedCount) > 0) return '看见短板，也看见继续前进的方向'
  if (Number(summary.value.gpa) >= 3.5) return '学习状态稳健，继续保持你的节奏'
  if (Number(summary.value.averageScore) >= 75) return '基础扎实，正在积累更大的进步'
  return '找到节奏，一点一点把优势建立起来'
})

const insightText = computed(() => {
  if (!hasRecords.value) {
    return '当前还没有已发布的课程成绩。完成课程考核并经教务发布后，这里会生成你的学业画像。'
  }
  const parts = [
    `已发布 ${summary.value.courseCount} 门课程，累计获得 ${formatNumber(summary.value.creditsEarned, 1)} 学分。`,
  ]
  if (strongest.value) {
    parts.push(`目前总评最高的课程是《${strongest.value.courseName}》，取得 ${formatScore(strongest.value.finalScore)} 分。`)
  }
  if (Number(summary.value.failedCount) > 0) {
    parts.push(`有 ${summary.value.failedCount} 门课程未通过，建议重点查看“需要关注”列表。`)
  } else {
    parts.push('目前没有不及格课程，继续保持稳定的学习节奏。')
  }
  return parts.join('')
})

function categoryTone(name) {
  return CATEGORY_TONES[name] || 'slate'
}

function scoreWidth(value) {
  const score = Number(value)
  if (Number.isNaN(score)) return '0%'
  return `${Math.max(0, Math.min(100, score))}%`
}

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
    analytics.value = await studentApi.analytics()
  } catch (err) {
    error.value = err.message || '请稍后重试'
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.student-analytics {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.insight-hero {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 30px;
  padding: 28px 32px;
  overflow: hidden;
  border-radius: var(--radius-lg);
  color: #ffffff;
  background:
    radial-gradient(circle at 80% 15%, rgba(186, 186, 186, 0.25), transparent 30%),
    radial-gradient(circle at 17% 125%, rgba(188, 188, 188, 0.24), transparent 34%),
    linear-gradient(118deg, #1e1e1e 0%, #383838 100%);
  box-shadow: 0 22px 52px rgba(40, 40, 40, 0.22);
}

.hero-copy {
  position: relative;
  z-index: 1;
  max-width: 760px;
}

.hero-eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 9px;
  border-radius: 99px;
  color: #e9e9e9;
  background: rgba(255, 255, 255, 0.1);
  font-size: 10.5px;
  font-weight: 600;
}

.hero-copy h2 {
  margin: 13px 0 8px;
  max-width: 620px;
  font-size: clamp(21px, 2.3vw, 28px);
  font-weight: 700;
  letter-spacing: -0.02em;
}

.hero-copy > p {
  margin: 0;
  max-width: 760px;
  color: #c7c7c7;
  font-size: 11.5px;
  line-height: 1.7;
}

.hero-metrics {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 8px;
  max-width: 670px;
  margin-top: 18px;
}

.hero-metrics > div {
  padding: 9px 12px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.055);
}

.hero-metrics span {
  display: block;
  margin-bottom: 3px;
  color: #b9b9b9;
  font-size: 9.5px;
}

.hero-metrics strong {
  color: #ffffff;
  font-size: 16px;
  font-weight: 680;
  font-variant-numeric: tabular-nums;
}

.hero-metrics strong small {
  color: #b9b9b9;
  font-size: 10px;
  font-weight: 500;
}

.hero-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
  margin-top: 17px;
}

.hero-action {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 36px;
  padding: 0 13px;
  border-radius: 9px;
  color: #363636;
  background: #f2f2f2;
  font-size: 11px;
  font-weight: 650;
  transition: 0.18s ease;
}

.hero-action:hover {
  transform: translateY(-1px);
  background: #ffffff;
}

.hero-note {
  color: #a5a5a5;
  font-size: 9.5px;
}

.gpa-panel {
  position: relative;
  z-index: 1;
  display: grid;
  flex: 0 0 232px;
  justify-items: center;
  gap: 10px;
}

.gpa-ring {
  display: grid;
  place-items: center;
  width: 184px;
  height: 184px;
  padding: 10px;
  border-radius: 50%;
  background: conic-gradient(#cdcdcd calc(var(--ring) * 1%), rgba(255, 255, 255, 0.13) 0);
  box-shadow: 0 22px 48px rgba(17, 17, 17, 0.28);
}

.gpa-ring-inner {
  display: grid;
  width: 100%;
  height: 100%;
  place-content: center;
  border-radius: 50%;
  background: #252525;
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.05);
  text-align: center;
}

.gpa-ring-inner strong {
  font-size: 42px;
  font-weight: 750;
  line-height: 1;
  letter-spacing: -0.03em;
}

.gpa-ring-inner span {
  margin-top: 7px;
  color: #b9b9b9;
  font-size: 9.5px;
}

.gpa-foot {
  display: flex;
  justify-content: space-between;
  width: 184px;
  color: #b4b4b4;
  font-size: 9.5px;
}

.hero-orbit {
  position: absolute;
  border: 1px solid rgba(255, 255, 255, 0.07);
  border-radius: 50%;
  pointer-events: none;
}

.orbit-one {
  top: -180px;
  right: 16%;
  width: 320px;
  height: 320px;
}

.orbit-two {
  right: -100px;
  bottom: -220px;
  width: 380px;
  height: 380px;
}

.analytics-grid {
  display: grid;
  gap: 16px;
}

.chart-grid {
  grid-template-columns: minmax(0, 1.35fr) minmax(0, 0.65fr);
}

.course-grid {
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.analytics-grid > .panel {
  min-width: 0;
}

.panel-head .soft-chip {
  flex: 0 0 auto;
}

.category-panel {
  padding-bottom: 20px;
}

.category-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(195px, 1fr));
  gap: 12px;
}

.category-card {
  padding: 15px 15px 13px;
  border: 1px solid #ececec;
  border-radius: 13px;
  background: #ffffff;
}

.category-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.category-name {
  display: inline-flex;
  align-items: center;
  padding: 3px 8px;
  border-radius: 6px;
  font-size: 10.5px;
  font-weight: 650;
}

.category-count {
  color: var(--muted);
  font-size: 10px;
}

.category-main {
  display: flex;
  align-items: baseline;
  gap: 6px;
  margin-top: 13px;
}

.category-main strong {
  color: var(--ink);
  font-size: 25px;
  font-weight: 740;
  line-height: 1;
  font-variant-numeric: tabular-nums;
}

.category-main span {
  color: var(--muted);
  font-size: 10px;
}

.category-bar {
  height: 6px;
  margin-top: 12px;
  border-radius: 99px;
  background: #f2f2f2;
  overflow: hidden;
}

.category-bar span {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, #929292, #bcbcbc);
  transition: width 0.35s ease;
}

.category-foot {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  margin-top: 9px;
  color: #898989;
  font-size: 10px;
}

.category-card.blue .category-name { color: #606060; background: #f2f2f2; }
.category-card.blue .category-bar span { background: linear-gradient(90deg, #6c6c6c, #9f9f9f); }
.category-card.violet .category-name { color: #747474; background: #f1f1f1; }
.category-card.violet .category-bar span { background: linear-gradient(90deg, #7b7b7b, #b2b2b2); }
.category-card.teal .category-name { color: #8d8d8d; background: #f6f6f6; }
.category-card.teal .category-bar span { background: linear-gradient(90deg, #a4a4a4, #cccccc); }
.category-card.slate .category-name { color: #6f6f6f; background: #f4f4f4; }

.course-list {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.course-row {
  display: flex;
  align-items: center;
  gap: 11px;
  padding: 11px 4px;
  border-bottom: 1px solid #f3f3f3;
}

.course-row:last-child {
  border-bottom: 0;
}

.course-rank {
  display: grid;
  flex: 0 0 auto;
  place-items: center;
  width: 24px;
  height: 24px;
  border-radius: 8px;
  color: #7c7c7c;
  background: #f6f6f6;
  font-size: 10px;
  font-weight: 700;
}

.course-rank.attention {
  color: #8a8a8a;
  background: #f7f7f7;
}

.course-main {
  flex: 1;
  min-width: 0;
}

.course-main .cell-main {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.course-main .cell-sub {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.course-result {
  display: flex;
  align-items: center;
  gap: 8px;
  flex: 0 0 auto;
}

.course-result strong {
  color: #535353;
  font-size: 15px;
  font-weight: 720;
  font-variant-numeric: tabular-nums;
}

.course-result strong.danger {
  color: #7c7c7c;
}

.course-list + .empty-state,
.panel-body .empty-state {
  padding-bottom: 8px;
}

.panel-title svg {
  display: inline-block;
  margin-right: 4px;
  vertical-align: -3px;
}

.grade-excellent { color: #6c6c6c; background: #f2f2f2; }
.grade-good { color: #8d8d8d; background: #f6f6f6; }
.grade-medium { color: #8e8e8e; background: #f7f7f7; }
.grade-pass { color: #747474; background: #f1f1f1; }
.grade-fail { color: #7c7c7c; background: #f4f4f4; }
.grade-none { color: #7b7b7b; background: #f5f5f5; }

@media (max-width: 1100px) {
  .chart-grid,
  .course-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 900px) {
  .insight-hero {
    flex-direction: column;
    align-items: flex-start;
    gap: 22px;
    padding: 24px;
  }

  .gpa-panel {
    flex-basis: auto;
    justify-items: start;
  }

  .gpa-foot {
    width: 184px;
  }
}

@media (max-width: 620px) {
  .insight-hero {
    padding: 20px;
  }

  .hero-metrics {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .gpa-ring {
    width: 150px;
    height: 150px;
  }

  .gpa-ring-inner strong {
    font-size: 34px;
  }

  .gpa-foot {
    width: 150px;
  }

  .category-grid {
    grid-template-columns: 1fr;
  }

  .category-panel .panel-head {
    align-items: flex-start;
  }
}
</style>
