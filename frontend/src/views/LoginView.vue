<template>
  <div class="login-page">
    <section class="login-visual">
      <div class="visual-brand">
        <div class="brand-mark light">G</div>
        <div>
          <strong>GradeHub</strong>
          <span>大学成绩管理系统</span>
        </div>
      </div>

      <div class="visual-main">
        <div class="visual-copy">
          <span class="visual-kicker">教学运行 · 成绩管理</span>
          <h1>规范教学运行，<br /><em>清晰记录每一份成绩。</em></h1>
          <p>覆盖基础数据、教学班、成绩审核与学业分析，统一数据口径与操作流程。</p>
        </div>

        <div class="visual-points">
          <div class="visual-point">
            <span class="visual-point-index">01</span>
            <div>
              <strong>基础数据统一</strong>
              <p>专业、班级、教师与课程集中维护</p>
            </div>
          </div>
          <div class="visual-point">
            <span class="visual-point-index">02</span>
            <div>
              <strong>成绩流程规范</strong>
              <p>教师提交、教务审核后统一发布</p>
            </div>
          </div>
          <div class="visual-point">
            <span class="visual-point-index">03</span>
            <div>
              <strong>学业数据可查</strong>
              <p>按学期查询成绩单与学业绩点</p>
            </div>
          </div>
        </div>
      </div>

      <div class="visual-footer">
        <span>教学管理 · 数据规范 · 流程可查</span>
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
          <label class="field demo-field">
            <span class="demo-label">
              <strong>演示账号</strong>
              <small>选择后自动填入账号与密码</small>
            </span>
            <select v-model="selectedDemo" class="input" aria-label="选择演示账号" @change="applyDemo">
              <option value="">请选择演示账号</option>
              <option v-for="account in demoAccounts" :key="account.username" :value="account.username">
                {{ account.label }}（{{ account.username }}）
              </option>
            </select>
          </label>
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
import { reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowRight, CircleAlert, Eye, EyeOff, LockKeyhole, ShieldCheck, User } from 'lucide-vue-next'
import { auth, homeForRole } from '../stores/auth'
import { useToast } from '../composables/useToast'

const route = useRoute()
const router = useRouter()
const toast = useToast()

const form = reactive({ username: '', password: '' })
const loading = ref(false)
const error = ref('')
const showPassword = ref(false)
const selectedDemo = ref('')

const demoAccounts = [
  { label: '教务管理员', username: 'admin', password: 'Admin@123' },
  { label: '授课教师', username: 'T2023001', password: 'Teacher@123' },
  { label: '在校学生', username: '2024010101', password: 'Student@123' },
]

watch(
  () => form.username,
  (username) => {
    if (selectedDemo.value && username !== selectedDemo.value) selectedDemo.value = ''
  },
)

function applyDemo() {
  const account = demoAccounts.find((item) => item.username === selectedDemo.value)
  if (!account) return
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
