<script setup>
// 区块标题：站台大字，标题下一条通栏粗线；右侧可放一个链接（slot="aside"）
defineProps({
  lead: { type: String, default: '' },
  highlight: { type: String, required: true },
  tip: { type: String, default: '' },
  as: { type: String, default: 'h2' },
})
</script>

<template>
  <div class="section-title">
    <div class="row">
      <component :is="as" class="heading display">{{ lead }}{{ highlight }}</component>
      <div v-if="$slots.aside" class="aside"><slot name="aside" /></div>
    </div>
    <p v-if="tip" class="tip">{{ tip }}</p>
  </div>
</template>

<style scoped>
.section-title { max-width: var(--wide-w); margin: 0 auto 40px; padding: 0 var(--gutter); }
.row {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px 32px;
  padding-bottom: 14px;
  border-bottom: var(--stroke-line) solid var(--c-ink);
}
.heading { font-size: var(--fs-3xl); line-height: 1.1; }
.tip { margin-top: 14px; max-width: 40em; font-size: 17px; color: var(--c-text-2); }
.aside { padding-bottom: 4px; font-size: 15px; font-weight: 600; }
.aside :deep(a) { color: var(--c-ink); text-decoration: underline; text-decoration-thickness: 1.5px; text-underline-offset: 5px; }
.aside :deep(a:hover) { text-decoration-thickness: 3px; }
@media (max-width: 767px) {
  .section-title { margin-bottom: 28px; }
  .tip { font-size: 15px; }
}
</style>
