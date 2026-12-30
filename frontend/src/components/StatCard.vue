<template>
  <article class="stat-card" :class="`tone-${tone}`">
    <div class="stat-top">
      <div class="stat-icon">
        <component :is="icon" :size="21" :stroke-width="1.9" />
      </div>
      <span v-if="badge" class="stat-badge">{{ badge }}</span>
    </div>
    <div class="stat-value">{{ value }}</div>
    <div class="stat-label">{{ label }}</div>
    <p v-if="hint" class="stat-hint">{{ hint }}</p>
  </article>
</template>

<script setup>
defineProps({
  label: { type: String, required: true },
  value: { type: [String, Number], default: '—' },
  hint: { type: String, default: '' },
  badge: { type: String, default: '' },
  icon: { type: [Object, Function], default: null },
  tone: { type: String, default: 'blue' },
})
</script>
