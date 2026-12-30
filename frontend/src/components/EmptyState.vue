<template>
  <div class="empty-state">
    <div class="empty-icon">
      <component :is="icon" :size="28" :stroke-width="1.6" />
    </div>
    <h4>{{ title }}</h4>
    <p>{{ description }}</p>
    <slot />
  </div>
</template>

<script setup>
import { Inbox } from 'lucide-vue-next'

defineProps({
  title: { type: String, default: '暂无数据' },
  description: { type: String, default: '调整筛选条件后再试试，或等待新的业务数据。' },
  icon: { type: [Object, Function], default: Inbox },
})
</script>
