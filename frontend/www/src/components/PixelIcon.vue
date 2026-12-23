<script setup>
import { computed } from 'vue'
import { pixelIcons } from '../data/pixelIcons.js'

const props = defineProps({
  name: { type: String, required: true },
  size: { type: Number, default: 36 },
})
// 同一行相邻的实心格合并成一段，避免缩放时出现接缝
const path = computed(() =>
  pixelIcons[props.name]
    .flatMap((row, y) => [...row.matchAll(/#+/g)].map((m) => `M${m.index} ${y}h${m[0].length}v1h-${m[0].length}z`))
    .join(''),
)
</script>

<template>
  <svg :width="size" :height="size" viewBox="0 0 12 12" shape-rendering="crispEdges" aria-hidden="true"><path :d="path" /></svg>
</template>

<style scoped>
svg { display: block; flex: none; fill: var(--c-brand); }
</style>
