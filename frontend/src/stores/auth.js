import { reactive } from 'vue'
import { authApi } from '../api'

const TOKEN_KEY = 'gradehub_token'
const USER_KEY = 'gradehub_user'

function readUser() {
  try {
    return JSON.parse(localStorage.getItem(USER_KEY) || 'null')
  } catch {
    return null
  }
}

export function homeForRole(role) {
  if (role === 'ADMIN') return '/admin/dashboard'
  if (role === 'TEACHER') return '/teacher/dashboard'
  if (role === 'STUDENT') return '/student/dashboard'
  return '/login'
}

export const auth = reactive({
  token: localStorage.getItem(TOKEN_KEY) || '',
  user: readUser(),

  async login(credentials) {
    const response = await authApi.login(credentials)
    this.token = response.token
    this.user = response.user
    localStorage.setItem(TOKEN_KEY, response.token)
    localStorage.setItem(USER_KEY, JSON.stringify(response.user))
    return response.user
  },

  async refresh() {
    const user = await authApi.me()
    this.user = user
    localStorage.setItem(USER_KEY, JSON.stringify(user))
    return user
  },

  async logout() {
    try {
      await authApi.logout()
    } catch {
      // 本地凭证无论如何都需要清理
    }
    this.clear()
  },

  async changePassword(payload) {
    return authApi.changePassword(payload)
  },

  clear() {
    this.token = ''
    this.user = null
    localStorage.removeItem(TOKEN_KEY)
    localStorage.removeItem(USER_KEY)
  },
})
