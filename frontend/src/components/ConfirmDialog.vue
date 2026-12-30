<template>
  <AppModal
    :model-value="modelValue"
    :title="title"
    :width="440"
    @update:model-value="$emit('update:modelValue', $event)"
  >
    <div class="confirm-content">
      <div class="confirm-icon" :class="{ danger }">
        <TriangleAlert :size="22" />
      </div>
      <p>{{ message }}</p>
    </div>
    <template #footer>
      <button class="btn btn-ghost" type="button" @click="$emit('update:modelValue', false)">取消</button>
      <button class="btn" :class="danger ? 'btn-danger' : 'btn-primary'" type="button" :disabled="loading" @click="$emit('confirm')">
        <span v-if="loading" class="spinner small"></span>
        {{ confirmText }}
      </button>
    </template>
  </AppModal>
</template>

<script setup>
import AppModal from './AppModal.vue'
import { TriangleAlert } from 'lucide-vue-next'

defineProps({
  modelValue: { type: Boolean, default: false },
  title: { type: String, default: '确认操作' },
  message: { type: String, default: '' },
  confirmText: { type: String, default: '确认' },
  danger: { type: Boolean, default: true },
  loading: { type: Boolean, default: false },
})
defineEmits(['update:modelValue', 'confirm'])
</script>
