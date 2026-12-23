<script setup>
defineProps({
  title: { type: String, required: true },
  version: { type: String, required: true },
  effectiveDate: { type: String, required: true },
})
</script>

<template>
  <article class="legal">
    <h1>{{ title }}</h1>
    <p class="meta">版本：{{ version }}　生效日期：{{ effectiveDate }}</p>
    <div class="body"><slot /></div>
  </article>
</template>

<style scoped>
.legal { max-width: var(--wide-w); margin: 0 auto; padding: var(--page-top) var(--gutter) 0; }
h1 { font-size: var(--fs-3xl); line-height: 1.3; }
.meta { margin-top: 10px; font-size: 13px; color: var(--c-text-3); }
.body { max-width: 52em; margin-top: 28px; font-size: 15px; line-height: 2; color: var(--c-text-2); }
.body :deep(h2) { margin: 26px 0 8px; font-size: 17px; color: var(--c-text); }
.body :deep(p) { margin-bottom: 8px; }
.body :deep(ol), .body :deep(ul) { margin: 0 0 8px 1.6em; }
.body :deep(ol) { list-style: decimal; }
.body :deep(ul) { list-style: disc; }
.body :deep(strong) { color: var(--c-text); }
.body :deep(a) { color: var(--c-brand); }
@media (max-width: 599px) { .body { font-size: 14px; } }
</style>
