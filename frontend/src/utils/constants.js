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

export const CHART_COLORS = ['#6c6c6c', '#a4a4a4', '#b1b1b1', '#7b7b7b', '#858585', '#9b9b9b', '#b8b8b8', '#9e9e9e']

export const BAND_COLORS = {
  优秀: '#6c6c6c',
  良好: '#a4a4a4',
  中等: '#b1b1b1',
  及格: '#7b7b7b',
  不及格: '#858585',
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
