/**
 * 本地 UI 冒烟测试与截图脚本（使用 Chrome DevTools Protocol，无额外 npm 依赖）
 * 用法：node scripts/ui_capture.mjs
 * 可通过环境变量 CHROME_PATH 指定 Chrome/Edge 路径；
 * 可通过 UI_BASE_URL、UI_API_URL、UI_OUT、UI_REPORT 切换到 Docker 部署或指定输出位置。
 */
import { spawn } from 'node:child_process'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'

const BASE = process.env.UI_BASE_URL || 'http://127.0.0.1:5173'
const API = process.env.UI_API_URL || 'http://127.0.0.1:8080'
const CHROME = process.env.CHROME_PATH || 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe'
const OUT = path.resolve(process.env.UI_OUT || 'docs/screenshots')
const REPORT_PATH = path.resolve(process.env.UI_REPORT || 'docs/ui-smoke-report.json')
const PORT = 9229
const profile = path.join(os.tmpdir(), `gradehub-cdp-${Date.now()}`)
fs.mkdirSync(OUT, { recursive: true })

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms))
let chrome

async function waitFor(fn, label, timeout = 25000, interval = 250) {
  const start = Date.now()
  let lastError
  while (Date.now() - start < timeout) {
    try {
      const value = await fn()
      if (value) return value
    } catch (error) {
      lastError = error
    }
    await sleep(interval)
  }
  throw new Error(`Timed out waiting for ${label}${lastError ? `: ${lastError.message}` : ''}`)
}

async function startChrome() {
  chrome = spawn(CHROME, [
    '--headless=new',
    '--disable-gpu',
    '--hide-scrollbars',
    `--remote-debugging-port=${PORT}`,
    '--remote-allow-origins=*',
    `--user-data-dir=${profile}`,
    '--no-first-run',
    '--no-default-browser-check',
    '--disable-extensions',
    '--window-size=1440,1000',
    'about:blank',
  ], { stdio: 'ignore' })
  await waitFor(async () => {
    const response = await fetch(`http://127.0.0.1:${PORT}/json/list`)
    return response.ok
  }, 'Chrome CDP port', 20000)
}

class CDP {
  constructor(url) {
    this.url = url
    this.id = 0
    this.pending = new Map()
    this.listeners = new Map()
    this.ws = null
  }

  connect() {
    return new Promise((resolve, reject) => {
      this.ws = new WebSocket(this.url)
      this.ws.onopen = () => resolve()
      this.ws.onerror = (event) => reject(new Error(`WebSocket error: ${event.message || 'unknown'}`))
      this.ws.onmessage = (event) => {
        const message = JSON.parse(event.data)
        if (message.id) {
          const handler = this.pending.get(message.id)
          if (!handler) return
          this.pending.delete(message.id)
          if (message.error) handler.reject(new Error(message.error.message))
          else handler.resolve(message.result)
          return
        }
        const handlers = this.listeners.get(message.method) || []
        handlers.forEach((handler) => handler(message.params))
      }
    })
  }

  call(method, params = {}) {
    return new Promise((resolve, reject) => {
      const id = ++this.id
      const timer = setTimeout(() => {
        this.pending.delete(id)
        reject(new Error(`CDP timeout: ${method}`))
      }, 30000)
      this.pending.set(id, {
        resolve: (result) => {
          clearTimeout(timer)
          resolve(result)
        },
        reject: (error) => {
          clearTimeout(timer)
          reject(error)
        },
      })
      this.ws.send(JSON.stringify({ id, method, params }))
    })
  }

  on(method, handler) {
    const handlers = this.listeners.get(method) || []
    handlers.push(handler)
    this.listeners.set(method, handlers)
  }
}

async function main() {
  await startChrome()
  const targets = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json()
  const target = targets.find((item) => item.type === 'page')
  const cdp = new CDP(target.webSocketDebuggerUrl)
  await cdp.connect()

  const errors = []
  const badResponses = []
  const pages = []
  let currentLabel = 'startup'

  cdp.on('Runtime.exceptionThrown', ({ exceptionDetails }) => {
    errors.push({ page: currentLabel, type: 'exception', text: exceptionDetails.exception?.description || exceptionDetails.text })
  })
  cdp.on('Runtime.consoleAPICalled', ({ type, args }) => {
    if (type !== 'error') return
    errors.push({ page: currentLabel, type: 'console.error', text: args.map((arg) => arg.value ?? arg.description ?? '').join(' ') })
  })
  cdp.on('Log.entryAdded', ({ entry }) => {
    if (entry.level !== 'error') return
    errors.push({ page: currentLabel, type: `log.${entry.source}`, text: entry.text })
  })
  cdp.on('Network.responseReceived', ({ response }) => {
    if (response.status >= 400) {
      badResponses.push({ page: currentLabel, status: response.status, url: response.url })
    }
  })

  await cdp.call('Page.enable')
  await cdp.call('Runtime.enable')
  await cdp.call('Log.enable')
  await cdp.call('Network.enable')
  await cdp.call('Emulation.setDeviceMetricsOverride', { width: 1440, height: 1000, deviceScaleFactor: 1, mobile: false })

  async function evaluate(expression, awaitPromise = true) {
    const result = await cdp.call('Runtime.evaluate', { expression, awaitPromise, returnByValue: true })
    if (result.exceptionDetails) {
      throw new Error(result.exceptionDetails.exception?.description || result.exceptionDetails.text)
    }
    return result.result.value
  }

  async function waitLoaded() {
    await waitFor(async () => evaluate('document.readyState === "complete"'), 'document ready')
    await waitFor(async () => evaluate('!document.querySelector(".loading-block")'), 'loading blocks hidden', 20000)
    await sleep(1200)
  }

  async function goto(route) {
    const url = route.startsWith('http') ? route : `${BASE}${route}`
    await cdp.call('Page.navigate', { url })
    await waitFor(async () => {
      try {
        return await evaluate('document.readyState === "complete" && location.href')
      } catch {
        return false
      }
    }, `navigation ${route}`)
    await waitLoaded()
  }

  async function clearSession() {
    await cdp.call('Storage.clearDataForOrigin', {
      origin: BASE,
      storageTypes: 'local_storage',
    })
    await cdp.call('Network.clearBrowserCookies')
  }

  async function login(username, password, homePath) {
    await clearSession()
    await goto('/login')
    const filled = await evaluate(`(() => {
      const setValue = (el, value) => {
        const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set
        setter.call(el, value)
        el.dispatchEvent(new Event('input', { bubbles: true }))
      }
      const username = document.querySelector('input[autocomplete="username"]')
      const password = document.querySelector('input[autocomplete="current-password"]')
      if (!username || !password) return false
      setValue(username, ${JSON.stringify(username)})
      setValue(password, ${JSON.stringify(password)})
      document.querySelector('form.login-form button[type="submit"]').click()
      return true
    })()`)
    if (!filled) throw new Error('Login form inputs not found')
    await waitFor(async () => evaluate(`location.pathname === ${JSON.stringify(homePath)}`), `login redirect to ${homePath}`)
    await waitLoaded()
  }

  async function screenshot(name, fullPage = true) {
    await evaluate('window.scrollTo(0, 0)')
    await sleep(350)
    const metrics = await cdp.call('Page.getLayoutMetrics')
    const width = fullPage ? metrics.cssContentSize.width : metrics.cssLayoutViewport.clientWidth
    const height = fullPage ? metrics.cssContentSize.height : metrics.cssLayoutViewport.clientHeight
    const screenshotData = await cdp.call('Page.captureScreenshot', {
      format: 'png',
      captureBeyondViewport: fullPage,
      clip: { x: 0, y: 0, width, height, scale: 1 },
    })
    const filename = `${name}.png`
    fs.writeFileSync(path.join(OUT, filename), Buffer.from(screenshotData.data, 'base64'))
    return { file: filename, width: Math.round(width), height: Math.round(height) }
  }

  async function recordPage(label, route, screenshotName, selectors = []) {
    currentLabel = label
    await goto(route)
    const info = await evaluate(`(() => {
      const text = document.body.innerText
      const sidebar = [...document.querySelectorAll('.nav-item')].map((el) => el.textContent.trim())
      const title = document.querySelector('.topbar-title h1')?.textContent?.trim() || document.title
      return { title, textLength: text.length, sidebar }
    })()`)
    const selectorChecks = {}
    for (const selector of selectors) {
      selectorChecks[selector] = await evaluate(`Boolean(document.querySelector(${JSON.stringify(selector)}))`)
    }
    const shot = await screenshot(screenshotName)
    pages.push({ label, route, ...info, selectors: selectorChecks, screenshot: shot })
  }

  // 登录页截图
  currentLabel = 'login'
  await clearSession()
  await goto('/login')
  await screenshot('01-login')

  const loginDemo = await evaluate(`(() => {
    const select = document.querySelector('select[aria-label="选择演示账号"]')
    if (!select) return { found: false }
    const options = [...select.options].filter((option) => option.value).map((option) => option.value)
    select.value = 'admin'
    select.dispatchEvent(new Event('change', { bubbles: true }))
    return { found: true, options, selected: select.value }
  })()`)
  await sleep(200)
  const demoFilled = await evaluate(`(() => ({
    selected: document.querySelector('select[aria-label="选择演示账号"]')?.value || '',
    username: document.querySelector('input[autocomplete="username"]')?.value || '',
    passwordLength: (document.querySelector('input[autocomplete="current-password"]')?.value || '').length,
  }))()`)
  loginDemo.filled = demoFilled

  // 管理员
  await login('admin', 'Admin@123', '/admin/dashboard')
  await recordPage('管理员-数据总览', '/admin/dashboard', '02-admin-dashboard', ['.stats-grid', '.panel'])
  await recordPage('管理员-学生管理', '/admin/students', '03-admin-students', ['.data-table'])
  await recordPage('管理员-教师管理', '/admin/teachers', '04-admin-teachers', ['.data-table'])
  await recordPage('管理员-课程库', '/admin/courses', '05-admin-courses', ['.data-table'])
  await recordPage('管理员-教学班管理', '/admin/offerings', '06-admin-offerings', ['.offering-card, .data-table'])
  await recordPage('管理员-专业建设', '/admin/majors', '07-admin-majors', ['.major-grid, .major-card'])
  await recordPage('管理员-班级管理', '/admin/classes', '08-admin-classes', ['.class-grid, .data-table'])
  await recordPage('管理员-教学质量分析', '/admin/analytics', '09-admin-analytics', ['canvas'])

  // 教师
  await login('T2023001', 'Teacher@123', '/teacher/dashboard')
  await recordPage('教师-教学工作台', '/teacher/dashboard', '10-teacher-dashboard', ['.panel'])
  await recordPage('教师-我的教学班', '/teacher/offerings', '11-teacher-offerings', ['.offering-card'])
  const gradeOffering = await evaluate(`(async () => {
    const token = localStorage.getItem('gradehub_token')
    const response = await fetch('/api/teacher/offerings', { headers: { Authorization: 'Bearer ' + token } })
    const rows = await response.json()
    const chosen = rows.find((item) => item.gradeStatus === 'DRAFT') || rows.find((item) => item.gradeStatus === 'SUBMITTED') || rows[0]
    return chosen ? { id: chosen.id, status: chosen.gradeStatus, course: chosen.courseName } : null
  })()`)
  if (!gradeOffering) throw new Error('No teacher offering available')
  await recordPage('教师-成绩录入', `/teacher/offerings/${gradeOffering.id}/grades`, '12-teacher-grade-entry', ['.grade-table, .data-table'])

  // 学生
  await login('2024010101', 'Student@123', '/student/dashboard')
  await recordPage('学生-我的学业', '/student/dashboard', '13-student-dashboard', ['.panel'])
  await recordPage('学生-成绩单', '/student/transcript', '14-student-transcript', ['.transcript-table'])
  await recordPage('学生-学业分析', '/student/analytics', '15-student-analytics', ['canvas'])

  // 响应式冒烟
  currentLabel = 'mobile-student-dashboard'
  await cdp.call('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 1, mobile: true })
  await goto('/student/dashboard')
  const mobileLayout = await evaluate(`(() => ({
    innerWidth: window.innerWidth,
    clientWidth: document.documentElement.clientWidth,
    scrollWidth: document.documentElement.scrollWidth,
    bodyScrollWidth: document.body.scrollWidth,
  }))()`)
  await screenshot('16-mobile-student-dashboard')
  const mobileOpen = await evaluate(`(() => {
    const button = document.querySelector('.menu-toggle')
    if (!button) return false
    button.click()
    return true
  })()`)
  await sleep(450)
  if (mobileOpen) await screenshot('17-mobile-sidebar', false)

  const report = {
    base: BASE,
    api: API,
    generatedAt: new Date().toISOString(),
    gradeOffering,
    loginDemo,
    pages,
    mobileLayout,
    errors,
    badResponses,
  }
  fs.writeFileSync(REPORT_PATH, JSON.stringify(report, null, 2))
  console.log(JSON.stringify({ pages: pages.length, gradeOffering, loginDemo, errors, badResponses, screenshots: pages.map((item) => item.screenshot.file) }, null, 2))
  await cdp.call('Browser.close')
  await sleep(800)
}

try {
  await main()
} catch (error) {
  console.error(error)
  process.exitCode = 1
} finally {
  if (chrome) {
    try {
      chrome.kill()
    } catch {
      // ignore
    }
  }
  await sleep(500)
  try {
    fs.rmSync(profile, { recursive: true, force: true })
  } catch {
    // ignore locked temporary profile
  }
}
