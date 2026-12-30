import axios from 'axios'

const http = axios.create({
  baseURL: '/api',
  timeout: 20000,
})

http.interceptors.request.use((config) => {
  const token = localStorage.getItem('gradehub_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

http.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const status = error.response?.status
    const message =
      error.response?.data?.message ||
      (error.code === 'ECONNABORTED' ? '请求超时，请稍后重试' : '') ||
      (error.response ? '操作失败，请稍后重试' : '无法连接服务器，请确认后端服务已启动')

    if (status === 401 && !error.config?.url?.includes('/auth/login')) {
      localStorage.removeItem('gradehub_token')
      localStorage.removeItem('gradehub_user')
      window.dispatchEvent(new Event('auth-expired'))
    }

    return Promise.reject(Object.assign(new Error(message), { status, raw: error }))
  },
)

export default http
