export const ROLE_LABELS = {
  ADMIN: '教务管理员',
  TEACHER: '授课教师',
  STUDENT: '在校学生',
}

export const GRADE_STATUS = {
  DRAFT: { label: '草稿', tone: 'amber' },
  SUBMITTED: { label: '待审核', tone: 'blue' },
  PUBLISHED: { label: '已发布', tone: 'green' },
}

export const CHART_COLORS = ['#2f5cf6', '#14b8a6', '#f59e0b', '#8b5cf6', '#f43f5e', '#0ea5e9', '#84cc16', '#fb7185']

export const BAND_COLORS = {
  优秀: '#2f5cf6',
  良好: '#14b8a6',
  中等: '#f59e0b',
  及格: '#8b5cf6',
  不及格: '#f43f5e',
}

export const CATEGORY_TONES = {
  必修: 'blue',
  选修: 'violet',
  实践: 'teal',
  限选: 'violet',
  任选: 'teal',
}

export function scoreBand(score) {
  if (score === null || score === undefined) return '未录入'
  const value = Number(score)
  if (value >= 90) return '优秀'
  if (value >= 80) return '良好'
  if (value >= 70) return '中等'
  if (value >= 60) return '及格'
  return '不及格'
}
