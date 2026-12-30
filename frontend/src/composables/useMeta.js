import { ref } from 'vue'
import { metaApi } from '../api'

const EMPTY_OPTIONS = {
  majors: [],
  classes: [],
  teachers: [],
  courses: [],
  semesters: [],
}

export function useMeta() {
  const options = ref({ ...EMPTY_OPTIONS })
  const metaLoading = ref(false)

  async function loadMeta() {
    metaLoading.value = true
    try {
      const data = await metaApi.options()
      options.value = { ...EMPTY_OPTIONS, ...(data || {}) }
      return options.value
    } finally {
      metaLoading.value = false
    }
  }

  return { options, metaLoading, loadMeta }
}
