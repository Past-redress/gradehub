<template>
  <div ref="element" class="chart-host" :style="{ height: `${height}px` }"></div>
</template>

<script setup>
import { nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  option: { type: Object, required: true },
  height: { type: Number, default: 280 },
})

const element = ref(null)
let chart = null
let observer = null
let frame = null

function render() {
  if (!chart) return
  chart.setOption(props.option, true)
}

function resize() {
  if (frame) cancelAnimationFrame(frame)
  frame = requestAnimationFrame(() => chart?.resize())
}

onMounted(async () => {
  await nextTick()
  chart = echarts.init(element.value)
  render()
  observer = new ResizeObserver(resize)
  observer.observe(element.value)
})

watch(
  () => props.option,
  () => nextTick(render),
  { deep: true },
)

onBeforeUnmount(() => {
  observer?.disconnect()
  if (frame) cancelAnimationFrame(frame)
  chart?.dispose()
  chart = null
})
</script>

<style scoped>
.chart-host {
  width: 100%;
  min-width: 0;
}
</style>
