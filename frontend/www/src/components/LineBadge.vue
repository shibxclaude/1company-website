<script setup>
// 线路编号牌：方形色块 + 编号
defineProps({ line: { type: Object, required: true } })
</script>

<template>
  <span class="line-badge" :class="{ 'on-light': line.light }" :style="{ '--lc': line.color }">{{ line.no }}</span>
</template>
