<template>
  <span class="status-badge" :class="`status-${info.tone}`">
    <span class="status-dot"></span>{{ info.label }}
  </span>
</template>

<script setup>
import { computed } from 'vue'
import { GRADE_STATUS } from '../utils/constants'

const props = defineProps({
  status: { type: String, default: 'DRAFT' },
})

const info = computed(() => GRADE_STATUS[props.status] || { label: props.status || '未知', tone: 'slate' })
</script>
