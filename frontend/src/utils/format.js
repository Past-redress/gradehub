export function formatNumber(value, digits = 0) {
  if (value === null || value === undefined || value === '') return '—'
  const number = Number(value)
  if (Number.isNaN(number)) return '—'
  return number.toLocaleString('zh-CN', {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  })
}

export function formatScore(value) {
  if (value === null || value === undefined) return '—'
  const number = Number(value)
  return Number.isNaN(number) ? '—' : number.toFixed(1)
}

export function formatPercent(value) {
  if (value === null || value === undefined) return '—'
  const number = Number(value)
  return Number.isNaN(number) ? '—' : `${number.toFixed(1)}%`
}

export function formatGpa(value) {
  if (value === null || value === undefined) return '—'
  const number = Number(value)
  return Number.isNaN(number) ? '—' : number.toFixed(2)
}

export function formatDate(value, withTime = false) {
  if (!value) return '—'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return String(value)
  const pad = (n) => String(n).padStart(2, '0')
  const base = `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`
  return withTime ? `${base} ${pad(date.getHours())}:${pad(date.getMinutes())}` : base
}

export function semesterLabel(semester) {
  if (!semester) return '全部学期'
  const match = /^(\d{4})-(\d{4})-([12])$/.exec(semester)
  if (!match) return semester
  return `${match[1]}-${match[2]} 学年第${match[3] === '1' ? '一' : '二'}学期`
}

export function shortSemester(semester) {
  if (!semester) return '—'
  const match = /^(\d{4})-(\d{4})-([12])$/.exec(semester)
  if (!match) return semester
  return `${match[1].slice(2)}-${match[2].slice(2)}-${match[3]}`
}

export function formatFileSize(bytes) {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / 1024 / 1024).toFixed(2)} MB`
}
