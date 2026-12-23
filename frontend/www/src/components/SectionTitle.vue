<script setup>
// 区块标题：左对齐，标题 + 一句说明；右侧可放一个链接（slot="aside"）
defineProps({
  lead: { type: String, default: '' },
  highlight: { type: String, required: true },
  tip: { type: String, default: '' },
  as: { type: String, default: 'h2' },
})
</script>

<template>
  <div class="section-title">
    <div>
      <component :is="as" class="heading">{{ lead }}{{ highlight }}</component>
      <p v-if="tip" class="tip">{{ tip }}</p>
    </div>
    <div v-if="$slots.aside" class="aside"><slot name="aside" /></div>
  </div>
</template>

<style scoped>
.section-title { max-width: var(--wide-w); margin: 0 auto 32px; padding: 0 var(--gutter); display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 8px 24px; }
.section-title::before { content: ''; flex: 0 0 100%; height: 1px; margin-bottom: 16px; background: var(--c-line); }
.heading { font-size: var(--fs-2xl); line-height: 1.35; }
.tip { margin-top: 8px; max-width: var(--measure); color: var(--c-text-2); text-wrap: pretty; }
.aside { font-size: var(--fs-sm); }
.aside :deep(a) { color: var(--c-brand); text-decoration: underline; text-underline-offset: 3px; }
</style>
