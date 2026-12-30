<template>
  <div class="app-shell">
    <div v-if="mobileOpen" class="sidebar-scrim" @click="mobileOpen = false"></div>

    <aside class="sidebar" :class="{ open: mobileOpen }">
      <div class="sidebar-brand">
        <div class="brand-mark">G</div>
        <div class="brand-copy">
          <strong>GradeHub</strong>
          <span>大学成绩管理系统</span>
        </div>
        <button class="sidebar-close" type="button" aria-label="关闭菜单" @click="mobileOpen = false">
          <X :size="20" />
        </button>
      </div>

      <div class="role-card">
        <div class="role-card-icon">
          <component :is="roleIcon" :size="18" />
        </div>
        <div>
          <span>{{ roleLabel }}</span>
          <strong>{{ auth.user?.realName || auth.user?.username }}</strong>
        </div>
      </div>

      <nav class="sidebar-nav">
        <div v-for="group in menus" :key="group.label" class="nav-group">
          <span class="nav-group-label">{{ group.label }}</span>
          <RouterLink
            v-for="item in group.items"
            :key="item.to"
            :to="item.to"
            class="nav-item"
            :class="{ active: isActive(item) }"
            @click="mobileOpen = false"
          >
            <component :is="item.icon" :size="18" :stroke-width="1.9" />
            <span>{{ item.label }}</span>
            <span v-if="item.badge" class="nav-badge">{{ item.badge }}</span>
          </RouterLink>
        </div>
      </nav>

      <div class="sidebar-footer">
        <div class="sidebar-user">
          <div class="user-avatar small">{{ initials }}</div>
          <div class="sidebar-user-copy">
            <strong>{{ auth.user?.realName || '用户' }}</strong>
            <span>{{ auth.user?.username }}</span>
          </div>
        </div>
        <button class="icon-button sidebar-logout" type="button" aria-label="退出登录" title="退出登录" @click="handleLogout">
          <LogOut :size="17" />
        </button>
      </div>
    </aside>

    <div class="main-column">
      <header class="topbar">
        <div class="topbar-title">
          <button class="icon-button menu-toggle" type="button" aria-label="打开菜单" @click="mobileOpen = true">
            <Menu :size="21" />
          </button>
          <div>
            <h1>{{ route.meta.title || '工作台' }}</h1>
            <p>{{ route.meta.subtitle || 'GradeHub 教学管理平台' }}</p>
          </div>
        </div>

        <div class="topbar-actions">
          <div class="semester-chip">
            <CalendarDays :size="15" />
            <span>{{ currentSemester }}</span>
          </div>
          <div class="profile-wrap">
            <button class="profile-button" type="button" @click.stop="userMenuOpen = !userMenuOpen">
              <div class="user-avatar">{{ initials }}</div>
              <div class="profile-copy">
                <strong>{{ auth.user?.realName || '用户' }}</strong>
                <span>{{ roleLabel }}</span>
              </div>
              <ChevronDown :size="15" :class="{ rotated: userMenuOpen }" />
            </button>
            <div v-if="userMenuOpen" class="profile-menu">
              <div class="profile-menu-head">
                <strong>{{ auth.user?.realName }}</strong>
                <span>{{ auth.user?.username }} · {{ roleLabel }}</span>
              </div>
              <button type="button" @click="openPassword">
                <KeyRound :size="16" />修改密码
              </button>
              <button class="danger-line" type="button" @click="handleLogout">
                <LogOut :size="16" />退出登录
              </button>
            </div>
          </div>
        </div>
      </header>

      <main class="page-content">
        <router-view v-slot="{ Component }">
          <Transition name="page" mode="out-in">
            <component :is="Component" :key="route.fullPath" />
          </Transition>
        </router-view>
      </main>
    </div>
  </div>

  <div v-if="userMenuOpen" class="menu-dismiss" @click="userMenuOpen = false"></div>

  <AppModal v-model="passwordOpen" title="修改登录密码" subtitle="为了账号安全，修改成功后需要使用新密码重新登录">
    <form class="form-grid" @submit.prevent="submitPassword">
      <label class="field span-2">
        <span>当前密码</span>
        <input v-model="passwordForm.oldPassword" class="input" type="password" autocomplete="current-password" placeholder="请输入当前密码" required />
      </label>
      <label class="field">
        <span>新密码</span>
        <input v-model="passwordForm.newPassword" class="input" type="password" autocomplete="new-password" placeholder="6-50 位，含字母和数字" required />
      </label>
      <label class="field">
        <span>确认新密码</span>
        <input v-model="passwordForm.confirmPassword" class="input" type="password" autocomplete="new-password" placeholder="再次输入新密码" required />
      </label>
      <p v-if="passwordError" class="form-error span-2">{{ passwordError }}</p>
    </form>
    <template #footer>
      <button class="btn btn-ghost" type="button" @click="passwordOpen = false">取消</button>
      <button class="btn btn-primary" type="button" :disabled="passwordSaving" @click="submitPassword">
        <span v-if="passwordSaving" class="spinner small"></span>确认修改
      </button>
    </template>
  </AppModal>
</template>

<script setup>
import { computed, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  ChartColumn,
  ChevronDown,
  ClipboardList,
  FileText,
  GraduationCap,
  KeyRound,
  LayoutDashboard,
  Layers,
  LogOut,
  Menu,
  School,
  Users,
  X,
  BookOpen,
  Building2,
  Activity,
} from 'lucide-vue-next'
import { auth } from '../stores/auth'
import { ROLE_LABELS } from '../utils/constants'
import { shortSemester } from '../utils/format'
import { useToast } from '../composables/useToast'
import AppModal from './AppModal.vue'

const route = useRoute()
const router = useRouter()
const toast = useToast()

const mobileOpen = ref(false)
const userMenuOpen = ref(false)
const passwordOpen = ref(false)
const passwordSaving = ref(false)
const passwordError = ref('')
const passwordForm = reactive({ oldPassword: '', newPassword: '', confirmPassword: '' })

const role = computed(() => auth.user?.role || 'STUDENT')
const roleLabel = computed(() => ROLE_LABELS[role.value] || '用户')
const roleIcon = computed(() => (role.value === 'ADMIN' ? Building2 : role.value === 'TEACHER' ? Users : GraduationCap))
const initials = computed(() => (auth.user?.realName || auth.user?.username || 'U').slice(0, 1))

function semesterOfNow() {
  const now = new Date()
  const month = now.getMonth() + 1
  const first = month >= 8 ? now.getFullYear() : now.getFullYear() - 1
  return shortSemester(`${first}-${first + 1}-${month >= 8 ? 1 : 2}`)
}
const currentSemester = semesterOfNow()

const menus = computed(() => {
  if (role.value === 'ADMIN') {
    return [
      {
        label: '教学总览',
        items: [{ to: '/admin/dashboard', label: '数据总览', icon: LayoutDashboard }],
      },
      {
        label: '教务基础数据',
        items: [
          { to: '/admin/students', label: '学生管理', icon: GraduationCap },
          { to: '/admin/teachers', label: '教师管理', icon: Users },
          { to: '/admin/courses', label: '课程库', icon: BookOpen },
          { to: '/admin/majors', label: '专业建设', icon: School },
          { to: '/admin/classes', label: '班级管理', icon: Building2 },
        ],
      },
      {
        label: '教学运行',
        items: [
          { to: '/admin/offerings', label: '教学班管理', icon: Layers },
          { to: '/admin/analytics', label: '教学质量分析', icon: ChartColumn },
        ],
      },
    ]
  }
  if (role.value === 'TEACHER') {
    return [
      {
        label: '教学空间',
        items: [
          { to: '/teacher/dashboard', label: '教学工作台', icon: LayoutDashboard },
          { to: '/teacher/offerings', label: '我的教学班', icon: ClipboardList },
        ],
      },
    ]
  }
  return [
    {
      label: '学业空间',
      items: [
        { to: '/student/dashboard', label: '我的学业', icon: LayoutDashboard },
        { to: '/student/transcript', label: '成绩单', icon: FileText },
        { to: '/student/analytics', label: '学业分析', icon: Activity },
      ],
    },
  ]
})

function isActive(item) {
  return route.path === item.to || (item.to !== '/teacher/offerings' && route.path.startsWith(`${item.to}/`))
}

async function handleLogout() {
  userMenuOpen.value = false
  await auth.logout()
  toast.success('已安全退出')
  router.replace({ name: 'login' })
}

function openPassword() {
  userMenuOpen.value = false
  passwordError.value = ''
  Object.assign(passwordForm, { oldPassword: '', newPassword: '', confirmPassword: '' })
  passwordOpen.value = true
}

async function submitPassword() {
  passwordError.value = ''
  if (passwordForm.newPassword !== passwordForm.confirmPassword) {
    passwordError.value = '两次输入的新密码不一致'
    return
  }
  if (passwordForm.newPassword.length < 6) {
    passwordError.value = '新密码至少需要 6 位'
    return
  }
  passwordSaving.value = true
  try {
    await auth.changePassword({
      oldPassword: passwordForm.oldPassword,
      newPassword: passwordForm.newPassword,
    })
    passwordOpen.value = false
    auth.clear()
    toast.success('密码修改成功，请使用新密码重新登录')
    router.replace({ name: 'login' })
  } catch (error) {
    passwordError.value = error.message
  } finally {
    passwordSaving.value = false
  }
}
</script>
