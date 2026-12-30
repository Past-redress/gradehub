<template>
  <div v-if="total > 0" class="pagination">
    <span class="pagination-info">共 {{ total }} 条记录{{ totalPages > 1 ? ` · 第 ${page} / ${totalPages} 页` : '' }}</span>
    <div v-if="totalPages > 1" class="pagination-actions">
      <button class="btn btn-ghost btn-sm" type="button" :disabled="page <= 1" @click="go(page - 1)">
        <ChevronLeft :size="15" />上一页
      </button>
      <button
        v-for="number in visiblePages"
        :key="number"
        class="page-dot"
        :class="{ active: number === page }"
        type="button"
        @click="go(number)"
      >{{ number }}</button>
      <button class="btn btn-ghost btn-sm" type="button" :disabled="page >= totalPages" @click="go(page + 1)">
        下一页<ChevronRight :size="15" />
      </button>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { ChevronLeft, ChevronRight } from 'lucide-vue-next'

const props = defineProps({
  page: { type: Number, default: 1 },
  totalPages: { type: Number, default: 1 },
  total: { type: Number, default: 0 },
})
const emit = defineEmits(['change'])

const visiblePages = computed(() => {
  const pages = []
  const start = Math.max(1, Math.min(props.page - 2, props.totalPages - 4))
  const end = Math.min(props.totalPages, start + 4)
  for (let index = start; index <= end; index++) pages.push(index)
  return pages
})

function go(page) {
  if (page >= 1 && page <= props.totalPages && page !== props.page) {
    emit('change', page)
  }
}
</script>
