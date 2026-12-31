<template>
  <div class="analytics-page">
    <div class="page-topline">
      <p class="meta">
        <ChartColumn :size="16" />
        基于已发布成绩开展课程、专业与学生层面的教学质量分析
      </p>
      <button class="btn btn-ghost btn-sm" type="button" :disabled="loading" @click="loadAnalytics">
        <RefreshCw :size="15" :class="{ spinning: loading }" />刷新数据
      </button>
    </div>

    <div v-if="loading" class="loading-block panel"><span class="spinner dark"></span>正在汇总全校成绩数据…</div>
    <EmptyState v-else-if="error" title="分析数据加载失败" :description="error">
      <button class="btn btn-primary btn-sm" type="button" @click="loadAnalytics"><RefreshCw :size="15" />重新加载</button>
    </EmptyState>

    <template v-else-if="analytics">
      <section class="stats-grid five">
        <StatCard
          label="已发布成绩记录"
          :value="formatNumber(overview.recordCount)"
          hint="来自全校已发布教学班"
          :icon="ClipboardList"
          tone="blue"
        />
        <StatCard
          label="覆盖课程"
          :value="overview.courseCount"
          :hint="`${overview.offeringCount} 个已发布教学班`"
          :icon="BookOpen"
          tone="teal"
        />
        <StatCard
          label="全校平均分"
          :value="formatScore(overview.averageScore)"
          hint="按成绩记录加权计算"
          :icon="ChartColumn"
          tone="violet"
        />
        <StatCard
          label="全校及格率"
          :value="formatPercent(overview.passRate)"
          hint="总评成绩 ≥ 60 分"
          :icon="ShieldCheck"
          tone="amber"
        />
        <StatCard
          label="学业预警学生"
          :value="analytics.warningStudents.length"
          hint="存在不及格或 GPA 低于 2.0"
          :icon="TriangleAlert"
          tone="rose"
        />
      </section>

      <section class="grid-2 even charts-grid">
        <article class="panel">
          <div class="panel-head">
            <div>
              <h3 class="panel-title">总评成绩等级分布</h3>
              <p class="panel-sub">按优秀、良好、中等、及格、不及格划分</p>
            </div>
            <span class="soft-chip blue">成绩记录 {{ formatNumber(overview.recordCount) }}</span>
          </div>
          <BaseChart :option="scoreOption" :height="300" />
        </article>
        <article class="panel">
          <div class="panel-head">
            <div>
              <h3 class="panel-title">绩点分布</h3>
              <p class="panel-sub">总评成绩换算后的绩点段记录数量</p>
            </div>
            <span class="soft-chip teal">满分 5.0</span>
          </div>
          <BaseChart :option="pointOption" :height="300" />
        </article>
      </section>

      <section class="panel course-panel">
        <div class="panel-head">
          <div>
            <h3 class="panel-title">课程质量分析</h3>
            <p class="panel-sub">按课程汇总教学班数量、成绩记录、平均分与及格情况</p>
          </div>
          <span class="filter-count">{{ filteredCourseStats.length }} 门课程</span>
        </div>
        <div class="course-tools">
          <div class="search-box compact-search">
            <Search :size="15" />
            <input v-model="courseFilter.keyword" class="input" placeholder="课程代码 / 课程名称" />
          </div>
          <select v-model="courseFilter.category" class="input compact-select">
            <option value="">全部课程性质</option>
            <option value="必修">必修</option>
            <option value="选修">选修</option>
            <option value="实践">实践</option>
          </select>
          <select v-model="courseFilter.sort" class="input compact-select">
            <option value="default">按课程代码排序</option>
            <option value="averageDesc">平均分从高到低</option>
            <option value="passAsc">及格率从低到高</option>
            <option value="failDesc">不及格人数从多到少</option>
          </select>
        </div>
        <EmptyState
          v-if="!filteredCourseStats.length"
          title="暂无匹配的课程统计"
          description="调整课程筛选条件，或等待教师完成成绩发布后再查看分析。"
        />
        <div v-else class="table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>课程</th>
                <th>课程性质</th>
                <th class="numeric">教学班数</th>
                <th class="numeric">成绩记录</th>
                <th class="numeric">平均分</th>
                <th>及格率</th>
                <th class="numeric">不及格人数</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in filteredCourseStats" :key="item.courseId">
                <td>
                  <div class="cell-main">{{ item.courseName }}</div>
                  <div class="cell-sub">{{ item.courseCode }}</div>
                </td>
                <td>
                  <span class="soft-chip" :class="CATEGORY_TONES[item.category] || ''">{{ item.category }}</span>
                </td>
                <td class="numeric">{{ item.offeringCount }}</td>
                <td class="numeric strong">{{ formatNumber(item.recordCount) }}</td>
                <td class="numeric strong">{{ formatScore(item.averageScore) }}</td>
                <td>
                  <div class="progress-cell">
                    <div class="mini-progress" :class="{ teal: item.passRate >= 90 }">
                      <span :style="{ width: `${clampPercent(item.passRate)}%` }"></span>
                    </div>
                    <span>{{ formatPercent(item.passRate) }}</span>
                  </div>
                </td>
                <td class="numeric">
                  <span :class="item.failCount > 0 ? 'fail-count' : 'text-muted'">{{ item.failCount }}</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <section class="grid-2 even bottom-grid">
        <article class="panel">
          <div class="panel-head">
            <div>
              <h3 class="panel-title">专业学业概览</h3>
              <p class="panel-sub">各专业在校学生与已发布成绩的汇总表现</p>
            </div>
            <span class="soft-chip blue">{{ analytics.majorStats.length }} 个专业</span>
          </div>
          <div v-if="!analytics.majorStats.length" class="loading-block">暂无专业分析数据</div>
          <div v-else class="table-wrap">
            <table class="data-table">
              <thead>
                <tr>
                  <th>专业</th>
                  <th class="numeric">学生数</th>
                  <th class="numeric">成绩记录</th>
                  <th class="numeric">平均分</th>
                  <th class="numeric">及格率</th>
                  <th class="numeric">平均绩点</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="item in analytics.majorStats" :key="item.majorId">
                  <td class="strong">{{ item.majorName }}</td>
                  <td class="numeric">{{ item.studentCount }}</td>
                  <td class="numeric">{{ formatNumber(item.recordCount) }}</td>
                  <td class="numeric strong">{{ formatScore(item.averageScore) }}</td>
                  <td class="numeric">{{ formatPercent(item.passRate) }}</td>
                  <td class="numeric">
                    <span class="soft-chip" :class="item.gpa >= 2.5 ? 'blue' : 'amber'">{{ formatGpa(item.gpa) }}</span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </article>

        <article class="panel">
          <div class="panel-head">
            <div>
              <h3 class="panel-title">学业预警名单</h3>
              <p class="panel-sub">存在不及格成绩或 GPA 低于 2.0 的学生</p>
            </div>
            <span class="soft-chip rose">{{ analytics.warningStudents.length }} 人</span>
          </div>
          <EmptyState
            v-if="!analytics.warningStudents.length"
            title="暂无学业预警学生"
            description="当前已发布成绩中，所有学生均达到预警线以上。"
          />
          <div v-else class="table-wrap warning-wrap">
            <table class="data-table">
              <thead>
                <tr>
                  <th>学生</th>
                  <th>班级 / 专业</th>
                  <th class="numeric">不及格</th>
                  <th class="numeric">GPA</th>
                  <th class="numeric">平均分</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="item in analytics.warningStudents" :key="item.studentId">
                  <td>
                    <div class="cell-main">{{ item.name }}</div>
                    <div class="cell-sub">{{ item.studentNo }}</div>
                  </td>
                  <td>
                    <div class="cell-main small">{{ item.className }}</div>
                    <div class="cell-sub">{{ item.majorName }}</div>
                  </td>
                  <td class="numeric">
                    <span class="soft-chip" :class="item.failedCount > 0 ? 'rose' : 'amber'">{{ item.failedCount }} 门</span>
                  </td>
                  <td class="numeric strong" :class="{ 'low-gpa': Number(item.gpa) < 2.0 }">{{ formatGpa(item.gpa) }}</td>
                  <td class="numeric">{{ formatScore(item.averageScore) }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </article>
      </section>
    </template>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { BookOpen, ChartColumn, ClipboardList, RefreshCw, Search, ShieldCheck, TriangleAlert } from 'lucide-vue-next'
import { adminApi } from '../../api'
import { useToast } from '../../composables/useToast'
import { barOption } from '../../utils/charts'
import { BAND_COLORS, CATEGORY_TONES } from '../../utils/constants'
import { formatGpa, formatNumber, formatPercent, formatScore } from '../../utils/format'
import BaseChart from '../../components/BaseChart.vue'
import EmptyState from '../../components/EmptyState.vue'
import StatCard from '../../components/StatCard.vue'

const toast = useToast()
const loading = ref(true)
const analytics = ref(null)
const error = ref('')

const courseFilter = reactive({ keyword: '', category: '', sort: 'default' })

const overview = computed(() => {
  const stats = analytics.value?.courseStats || []
  const recordCount = stats.reduce((sum, item) => sum + Number(item.recordCount || 0), 0)
  const offeringCount = stats.reduce((sum, item) => sum + Number(item.offeringCount || 0), 0)
  const averageScore = recordCount
    ? stats.reduce((sum, item) => sum + Number(item.averageScore || 0) * item.recordCount, 0) / recordCount
    : null
  const passRate = recordCount
    ? stats.reduce((sum, item) => sum + Number(item.passRate || 0) * item.recordCount, 0) / recordCount
    : null
  return {
    recordCount,
    courseCount: stats.length,
    offeringCount,
    averageScore,
    passRate,
  }
})

const scoreOption = computed(() => {
  const items = analytics.value?.scoreDistribution || []
  return barOption(items, {
    seriesName: '成绩记录数',
    colorList: items.map((item) => BAND_COLORS[item.name] || '#2f5cf6'),
  })
})

const pointOption = computed(() => {
  const items = analytics.value?.gradePointDistribution || []
  return barOption(items, {
    horizontal: true,
    seriesName: '成绩记录数',
    color: '#14b8a6',
  })
})

const filteredCourseStats = computed(() => {
  const keyword = courseFilter.keyword.trim().toLowerCase()
  const list = (analytics.value?.courseStats || []).filter((item) => {
    const matchesKeyword =
      !keyword || [item.courseCode, item.courseName].some((value) => (value || '').toLowerCase().includes(keyword))
    const matchesCategory = !courseFilter.category || item.category === courseFilter.category
    return matchesKeyword && matchesCategory
  })
  const sorted = [...list]
  if (courseFilter.sort === 'averageDesc') {
    sorted.sort((a, b) => Number(b.averageScore) - Number(a.averageScore))
  } else if (courseFilter.sort === 'passAsc') {
    sorted.sort((a, b) => Number(a.passRate) - Number(b.passRate))
  } else if (courseFilter.sort === 'failDesc') {
    sorted.sort((a, b) => b.failCount - a.failCount)
  } else {
    sorted.sort((a, b) => (a.courseCode || '').localeCompare(b.courseCode || '', 'zh-CN'))
  }
  return sorted
})

function clampPercent(value) {
  return Math.max(0, Math.min(100, Number(value || 0)))
}

async function loadAnalytics() {
  loading.value = true
  error.value = ''
  try {
    analytics.value = await adminApi.analytics()
  } catch (err) {
    error.value = err.message || '请稍后重试'
    analytics.value = null
    toast.error(error.value)
  } finally {
    loading.value = false
  }
}

onMounted(loadAnalytics)
</script>

<style scoped>
.analytics-page {
  display: flex;
  flex-direction: column;
}

.page-topline .meta {
  color: var(--muted);
}

.charts-grid {
  margin-bottom: 16px;
}

.course-panel {
  margin-bottom: 16px;
}

.course-tools {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
  margin-bottom: 14px;
}

.compact-search {
  min-width: 240px;
  flex: 1;
  max-width: 360px;
}

.course-tools .compact-search .input {
  min-height: 36px;
}

.compact-select {
  width: auto;
  min-width: 168px;
  min-height: 36px;
  padding-top: 6px;
  padding-bottom: 6px;
  font-size: 12px;
}

.fail-count {
  color: #c62944;
  font-weight: 700;
}

.low-gpa {
  color: #c62944;
}

.small {
  font-size: 12px;
}

.warning-wrap {
  max-height: 420px;
  overflow: auto;
}

.warning-wrap th {
  position: sticky;
  top: 0;
  z-index: 1;
}

.spinning {
  animation: spin 0.8s linear infinite;
}

@media (max-width: 1200px) {
  .bottom-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 640px) {
  .compact-search {
    max-width: none;
    flex-basis: 100%;
  }

  .compact-select {
    flex: 1;
  }
}
</style>
