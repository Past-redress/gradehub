import http from './http'

export const authApi = {
  login: (data) => http.post('/auth/login', data),
  me: () => http.get('/auth/me'),
  logout: () => http.post('/auth/logout'),
  changePassword: (data) => http.put('/auth/password', data),
}

export const metaApi = {
  options: () => http.get('/meta/options'),
}

export const adminApi = {
  dashboard: () => http.get('/admin/dashboard'),
  analytics: () => http.get('/admin/analytics'),

  majors: () => http.get('/admin/majors'),
  createMajor: (data) => http.post('/admin/majors', data),
  updateMajor: (id, data) => http.put(`/admin/majors/${id}`, data),
  deleteMajor: (id) => http.delete(`/admin/majors/${id}`),

  classes: (params) => http.get('/admin/classes', { params }),
  createClass: (data) => http.post('/admin/classes', data),
  updateClass: (id, data) => http.put(`/admin/classes/${id}`, data),
  deleteClass: (id) => http.delete(`/admin/classes/${id}`),

  students: (params) => http.get('/admin/students', { params }),
  createStudent: (data) => http.post('/admin/students', data),
  updateStudent: (id, data) => http.put(`/admin/students/${id}`, data),
  deleteStudent: (id) => http.delete(`/admin/students/${id}`),
  resetStudentPassword: (id) => http.post(`/admin/students/${id}/reset-password`),

  teachers: () => http.get('/admin/teachers'),
  createTeacher: (data) => http.post('/admin/teachers', data),
  updateTeacher: (id, data) => http.put(`/admin/teachers/${id}`, data),
  deleteTeacher: (id) => http.delete(`/admin/teachers/${id}`),
  resetTeacherPassword: (id) => http.post(`/admin/teachers/${id}/reset-password`),

  courses: () => http.get('/admin/courses'),
  createCourse: (data) => http.post('/admin/courses', data),
  updateCourse: (id, data) => http.put(`/admin/courses/${id}`, data),
  deleteCourse: (id) => http.delete(`/admin/courses/${id}`),

  offerings: (params) => http.get('/admin/offerings', { params }),
  offering: (id) => http.get(`/admin/offerings/${id}`),
  createOffering: (data) => http.post('/admin/offerings', data),
  updateOffering: (id, data) => http.put(`/admin/offerings/${id}`, data),
  deleteOffering: (id) => http.delete(`/admin/offerings/${id}`),
  syncOfferingStudents: (id) => http.post(`/admin/offerings/${id}/sync-students`),
  offeringGrades: (id) => http.get(`/admin/offerings/${id}/grades`),
  publishOffering: (id) => http.post(`/admin/offerings/${id}/publish`),
  reopenOffering: (id) => http.post(`/admin/offerings/${id}/reopen`),
}

export const teacherApi = {
  dashboard: () => http.get('/teacher/dashboard'),
  offerings: () => http.get('/teacher/offerings'),
  grades: (id) => http.get(`/teacher/offerings/${id}/grades`),
  saveGrades: (id, data) => http.put(`/teacher/offerings/${id}/grades`, data),
  submitGrades: (id) => http.post(`/teacher/offerings/${id}/submit`),
}

export const studentApi = {
  dashboard: () => http.get('/student/dashboard'),
  transcript: (params) => http.get('/student/transcript', { params }),
  analytics: () => http.get('/student/analytics'),
}
