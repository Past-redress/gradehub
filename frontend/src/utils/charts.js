import * as echarts from 'echarts'
import { CHART_COLORS } from './constants'
import { shortSemester } from './format'

const AXIS_LABEL = { color: '#8f8f8f', fontSize: 11 }
const SPLIT_LINE = { lineStyle: { color: '#f1f1f1', type: 'dashed' } }

function categoryLabels(items, horizontal) {
  const rotate = !horizontal && items.length > 6 ? 28 : 0
  return {
    type: 'category',
    data: items.map((item) => item.name),
    axisTick: { show: false },
    axisLine: { lineStyle: { color: '#ececec' } },
    axisLabel: { ...AXIS_LABEL, rotate, interval: 0, hideOverlap: true },
  }
}

export function barOption(items, { horizontal = false, seriesName = '数量', color = '#6c6c6c', colorList = null } = {}) {
  const data = items.map((item, index) => ({
    value: Number(item.value || 0),
    itemStyle: {
      color: colorList?.[index] || color,
      borderRadius: horizontal ? [0, 6, 6, 0] : [6, 6, 0, 0],
    },
  }))
  const valueAxis = {
    type: 'value',
    axisLabel: AXIS_LABEL,
    splitLine: SPLIT_LINE,
    axisLine: { show: false },
  }
  const categoryAxis = categoryLabels(items, horizontal)

  return {
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: 8, right: 18, top: 16, bottom: 6, containLabel: true },
    xAxis: horizontal ? valueAxis : categoryAxis,
    yAxis: horizontal ? categoryAxis : valueAxis,
    series: [
      {
        name: seriesName,
        type: 'bar',
        data,
        barMaxWidth: horizontal ? 18 : 30,
        label: {
          show: true,
          position: horizontal ? 'right' : 'top',
          color: '#6f6f6f',
          fontSize: 10,
        },
      },
    ],
  }
}

export function donutOption(items, { seriesName = '分布', colors = CHART_COLORS } = {}) {
  return {
    color: colors,
    tooltip: { trigger: 'item', formatter: '{b}<br/>{c}（{d}%）' },
    legend: {
      bottom: 0,
      icon: 'circle',
      itemWidth: 8,
      itemHeight: 8,
      itemGap: 14,
      textStyle: { color: '#737373', fontSize: 11 },
    },
    series: [
      {
        name: seriesName,
        type: 'pie',
        radius: ['52%', '74%'],
        center: ['50%', '43%'],
        avoidLabelOverlap: true,
        itemStyle: { borderColor: '#ffffff', borderWidth: 2, borderRadius: 6 },
        label: { show: false },
        labelLine: { show: false },
        emphasis: { scale: true, scaleSize: 6 },
        data: items.map((item) => ({ name: item.name, value: Number(item.value || 0) })),
      },
    ],
  }
}

export function lineOption(items, { seriesName = 'GPA', color = '#6c6c6c', yMin = 0, yMax = 5 } = {}) {
  return {
    tooltip: { trigger: 'axis' },
    grid: { left: 8, right: 18, top: 20, bottom: 8, containLabel: true },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: items.map((item) => shortSemester(item.name)),
      axisTick: { show: false },
      axisLine: { lineStyle: { color: '#ececec' } },
      axisLabel: { ...AXIS_LABEL, hideOverlap: true },
    },
    yAxis: {
      type: 'value',
      min: yMin,
      max: yMax,
      splitLine: SPLIT_LINE,
      axisLabel: AXIS_LABEL,
    },
    series: [
      {
        name: seriesName,
        type: 'line',
        smooth: 0.35,
        symbol: 'circle',
        symbolSize: 7,
        data: items.map((item) => Number(item.value || 0)),
        lineStyle: { width: 2.5, color },
        itemStyle: { color, borderColor: '#ffffff', borderWidth: 2 },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: `${color}38` },
            { offset: 1, color: `${color}00` },
          ]),
        },
      },
    ],
  }
}

export function horizontalRankOption(items, { seriesName = '数量', color = '#6c6c6c' } = {}) {
  return barOption(items, { horizontal: true, seriesName, color })
}
