import { createRouter, createWebHistory } from 'vue-router'
import { auth, homeForRole } from '../stores/auth'
import AppShell from '../components/AppShell.vue'

const routes = [
  {
    path: '/login',
    name: 'login',
    component: () => import('../views/LoginView.vue'),
    meta: { public: true, title: '登录' },
  },
  {
    path: '/',
    component: AppShell,
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        redirect: () => homeForRole(auth.user?.role),
      },
      {
        path: 'admin/dashboard',
        name: 'admin-dashboard',
        component: () => import('../views/admin/AdminDashboard.vue'),
        meta: { roles: ['ADMIN'], title: '数据总览', subtitle: '洞察全校教学运行与成绩发布状态' },
      },
      {
        path: 'admin/students',
        name: 'admin-students',
        component: () => import('../views/admin/StudentsView.vue'),
        meta: { roles: ['ADMIN'], title: '学生管理', subtitle: '维护学生学籍档案与账号状态' },
      },
      {
        path: 'admin/teachers',
        name: 'admin-teachers',
        component: () => import('../views/admin/TeachersView.vue'),
        meta: { roles: ['ADMIN'], title: '教师管理', subtitle: '管理授课教师档案与登录账号' },
      },
      {
        path: 'admin/courses',
        name: 'admin-courses',
        component: () => import('../views/admin/CoursesView.vue'),
        meta: { roles: ['ADMIN'], title: '课程库', subtitle: '维护全校课程信息、学分与学时' },
      },
      {
        path: 'admin/offerings',
        name: 'admin-offerings',
        component: () => import('../views/admin/OfferingsView.vue'),
        meta: { roles: ['ADMIN'], title: '教学班管理', subtitle: '编排开课任务、管理学生名单并审核发布成绩' },
      },
      {
        path: 'admin/majors',
        name: 'admin-majors',
        component: () => import('../views/admin/MajorsView.vue'),
        meta: { roles: ['ADMIN'], title: '专业建设', subtitle: '维护专业目录、学制与授予学位信息' },
      },
      {
        path: 'admin/classes',
        name: 'admin-classes',
        component: () => import('../views/admin/ClassesView.vue'),
        meta: { roles: ['ADMIN'], title: '班级管理', subtitle: '维护行政班级与班主任信息' },
      },
      {
        path: 'admin/analytics',
        name: 'admin-analytics',
        component: () => import('../views/admin/AnalyticsView.vue'),
        meta: { roles: ['ADMIN'], title: '教学质量分析', subtitle: '基于已发布成绩的诊断与预警分析' },
      },
      {
        path: 'teacher/dashboard',
        name: 'teacher-dashboard',
        component: () => import('../views/teacher/TeacherDashboard.vue'),
        meta: { roles: ['TEACHER'], title: '教学工作台', subtitle: '掌握本学期教学任务与成绩录入进度' },
      },
      {
        path: 'teacher/offerings',
        name: 'teacher-offerings',
        component: () => import('../views/teacher/TeacherOfferings.vue'),
        meta: { roles: ['TEACHER'], title: '我的教学班', subtitle: '查看授课班级并进入成绩录入' },
      },
      {
        path: 'teacher/offerings/:id/grades',
        name: 'teacher-grades',
        component: () => import('../views/teacher/GradeEntryView.vue'),
        meta: { roles: ['TEACHER'], title: '成绩录入', subtitle: '录入平时与期末成绩，系统自动核算总评' },
      },
      {
        path: 'student/dashboard',
        name: 'student-dashboard',
        component: () => import('../views/student/StudentDashboard.vue'),
        meta: { roles: ['STUDENT'], title: '我的学业', subtitle: '查看学业概况与最新成绩动态' },
      },
      {
        path: 'student/transcript',
        name: 'student-transcript',
        component: () => import('../views/student/TranscriptView.vue'),
        meta: { roles: ['STUDENT'], title: '成绩单', subtitle: '按学期查询已发布的课程成绩' },
      },
      {
        path: 'student/analytics',
        name: 'student-analytics',
        component: () => import('../views/student/StudentAnalytics.vue'),
        meta: { roles: ['STUDENT'], title: '学业分析', subtitle: '发现优势课程与需要关注的学业环节' },
      },
    ],
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: () => (auth.token ? homeForRole(auth.user?.role) : '/login'),
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) return savedPosition
    return { top: 0 }
  },
})

router.beforeEach((to) => {
  const loggedIn = Boolean(auth.token)
  if (to.meta.public) {
    if (loggedIn && to.name === 'login') return homeForRole(auth.user?.role)
    return true
  }
  if (!loggedIn) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
  const roles = to.meta.roles
  if (roles && !roles.includes(auth.user?.role)) {
    return homeForRole(auth.user?.role)
  }
  return true
})

router.afterEach((to) => {
  document.title = `${to.meta.title || '工作台'} · GradeHub`
})

export default router
