<script setup>
import { computed } from 'vue'
import { money } from '../utils/money.js'

const props = defineProps({
  price: { type: [Number, String], default: null },
  originalPrice: { type: [Number, String], default: null },
  unit: { type: String, default: '' },
  from: { type: Boolean, default: false },
  size: { type: String, default: 'md' },
})
const unitText = computed(() => (props.unit === '年' ? '/年' : props.unit ? `/${props.unit}` : ''))
</script>

<template>
  <span class="price-tag" :class="`price-tag--${size}`">
    <template v-if="price !== null && price !== undefined">
      <strong class="now money">{{ money(price) }}</strong><span class="unit">{{ unitText }}{{ from ? ' 起' : '' }}</span>
      <del v-if="originalPrice" class="orig money">{{ money(originalPrice) }}</del>
    </template>
    <span v-else class="tbd">价格以咨询为准</span>
  </span>
</template>

<style scoped>
.price-tag { display: inline-flex; align-items: baseline; flex-wrap: wrap; gap: 2px 8px; color: var(--c-ink); }
.now { font-size: 24px; font-weight: 700; line-height: 1.1; }
.unit { font-size: 14px; color: var(--c-text-2); }
.orig { font-size: 14px; color: var(--c-text-3); }
.tbd { font-size: 15px; color: var(--c-text-2); }
.price-tag--lg .now { font-size: 40px; }
.price-tag--lg .unit { font-size: 16px; }
.price-tag--sm .now { font-size: 17px; }
.price-tag--sm .unit { font-size: 13px; }
</style>
