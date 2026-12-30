<template>
  <div class="toast-stack" aria-live="polite">
    <TransitionGroup name="toast">
      <div v-for="item in toasts" :key="item.id" class="toast-item" :class="`toast-${item.type}`">
        <component :is="iconFor(item.type)" :size="17" />
        <span>{{ item.message }}</span>
        <button class="toast-close" type="button" aria-label="关闭通知" @click="remove(item.id)">
          <X :size="14" />
        </button>
      </div>
    </TransitionGroup>
  </div>
</template>

<script setup>
import { CircleAlert, CircleCheck, Info, X } from 'lucide-vue-next'
import { useToast } from '../composables/useToast'

const { toasts, remove } = useToast()

function iconFor(type) {
  if (type === 'error') return CircleAlert
  if (type === 'info') return Info
  return CircleCheck
}
</script>
