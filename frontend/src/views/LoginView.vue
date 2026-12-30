<template>
  <div class="login-page">
    <section class="login-visual">
      <div class="visual-orb orb-one"></div>
      <div class="visual-orb orb-two"></div>
      <div class="visual-grid"></div>

      <div class="visual-brand">
        <div class="brand-mark light">G</div>
        <div>
          <strong>GradeHub</strong>
          <span>大学成绩管理系统</span>
        </div>
      </div>

      <div class="visual-copy">
        <span class="visual-kicker"><Sparkles :size="15" />SMART ACADEMIC OPERATION</span>
        <h1>让每一份成绩，<br /><em>都有迹可循。</em></h1>
        <p>从教学任务编排、成绩录入审核，到学业成绩单与质量分析，为高校教学运行提供一体化、规范化的数字支撑。</p>
      </div>

      <div class="visual-showcase">
        <div class="floating-card score-card">
          <div class="floating-card-head">
            <span>成绩单 · 计算机科学与技术</span>
            <span class="live-pill"><span></span>已发布</span>
          </div>
          <div class="course-line">
            <div class="course-line-icon"><BookOpen :size="17" /></div>
            <div>
              <strong>数据结构</strong>
              <span>专业必修 · 4.0 学分</span>
            </div>
            <b>92.5</b>
          </div>
          <div class="score-bar"><span style="width: 92.5%"></span></div>
          <div class="floating-card-foot">
            <span>绩点 <b>4.00</b></span>
            <span>等级 <b>A</b></span>
            <span>状态 <b>已通过</b></span>
          </div>
        </div>

        <div class="floating-card mini-card">
          <div class="mini-icon teal"><TrendingUp :size="19" /></div>
          <div>
            <span>本学期学业绩点</span>
            <strong>3.72</strong>
          </div>
          <span class="mini-trend">↗ 0.18</span>
        </div>

        <div class="floating-card mini-card second">
          <div class="mini-icon amber"><ShieldCheck :size="19" /></div>
          <div>
            <span>成绩发布流程</span>
            <strong>三级审核</strong>
          </div>
          <Check :size="18" class="check-mark" />
        </div>
      </div>

      <div class="visual-footer">
        <span>Teaching · Learning · Insight</span>
        <span>© 2026 GradeHub</span>
      </div>
    </section>

    <section class="login-panel">
      <div class="login-box">
        <div class="mobile-brand">
          <div class="brand-mark">G</div>
          <div>
            <strong>GradeHub</strong>
            <span>大学成绩管理系统</span>
          </div>
        </div>

        <div class="login-heading">
          <span class="eyebrow">WELCOME BACK</span>
          <h2>登录教学空间</h2>
          <p>使用教务账号、教师工号或学生学号登录系统</p>
        </div>

        <form class="login-form" @submit.prevent="submit">
          <label class="field">
            <span>用户名 / 学号 / 工号</span>
            <div class="input-with-icon">
              <User :size="18" />
              <input v-model.trim="form.username" class="input" type="text" autocomplete="username" placeholder="请输入账号" required />
            </div>
          </label>

          <label class="field">
            <span>登录密码</span>
            <div class="input-with-icon">
              <LockKeyhole :size="18" />
              <input
                v-model="form.password"
                class="input"
                :type="showPassword ? 'text' : 'password'"
                autocomplete="current-password"
                placeholder="请输入密码"
                required
              />
              <button class="input-action" type="button" :aria-label="showPassword ? '隐藏密码' : '显示密码'" @click="showPassword = !showPassword">
                <component :is="showPassword ? EyeOff : Eye" :size="18" />
              </button>
            </div>
          </label>

          <Transition name="error">
            <div v-if="error" class="login-error">
              <CircleAlert :size="17" />
              <span>{{ error }}</span>
            </div>
          </Transition>

          <button class="btn btn-primary btn-lg login-submit" type="submit" :disabled="loading">
            <span v-if="loading" class="spinner"></span>
            <span>{{ loading ? '正在验证身份...' : '登录系统' }}</span>
            <ArrowRight v-if="!loading" :size="19" />
          </button>
        </form>

        <div class="demo-section">
          <div class="demo-title">
            <span>演示账号</span>
            <span>点击即可填入，密码已预置</span>
          </div>
          <div class="demo-accounts">
            <button
              v-for="account in demoAccounts"
              :key="account.username"
              class="demo-account"
              :class="{ active: form.username === account.username }"
              type="button"
              @click="fill(account)"
            >
              <div class="demo-avatar" :class="account.tone">{{ account.initial }}</div>
              <div class="demo-copy">
                <strong>{{ account.label }}</strong>
                <span>{{ account.username }} / {{ account.password }}</span>
              </div>
            </button>
          </div>
        </div>

        <p class="login-note">
          <ShieldCheck :size="15" />
          系统采用 Token 认证与角色权限控制，教师提交、教务审核后统一发布成绩
        </p>
      </div>
    </section>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowRight, BookOpen, Check, CircleAlert, Eye, EyeOff, LockKeyhole, ShieldCheck, Sparkles, TrendingUp, User } from 'lucide-vue-next'
import { auth, homeForRole } from '../stores/auth'
import { useToast } from '../composables/useToast'

const route = useRoute()
const router = useRouter()
const toast = useToast()

const form = reactive({ username: '', password: '' })
const loading = ref(false)
const error = ref('')
const showPassword = ref(false)

const demoAccounts = [
  { label: '教务管理员', initial: '管', tone: 'blue', username: 'admin', password: 'Admin@123' },
  { label: '授课教师', initial: '师', tone: 'teal', username: 'T2023001', password: 'Teacher@123' },
  { label: '在校学生', initial: '生', tone: 'amber', username: '2023010101', password: 'Student@123' },
]

function fill(account) {
  form.username = account.username
  form.password = account.password
  error.value = ''
}

async function submit() {
  error.value = ''
  if (!form.username || !form.password) {
    error.value = '请输入完整的用户名和密码'
    return
  }
  loading.value = true
  try {
    const user = await auth.login({ username: form.username, password: form.password })
    toast.success(`欢迎回来，${user.realName || user.username}`)
    const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : ''
    await router.replace(redirect && redirect.startsWith(homeForRole(user.role)) ? redirect : homeForRole(user.role))
  } catch (err) {
    error.value = err.message || '登录失败，请检查账号或密码'
  } finally {
    loading.value = false
  }
}
</script>
