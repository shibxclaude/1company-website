<script setup>
defineProps({
  title: { type: String, required: true },
  version: { type: String, required: true },
  effectiveDate: { type: String, required: true },
})
</script>

<template>
  <article class="legal">
    <header class="head">
      <h1 class="display">{{ title }}</h1>
      <p class="meta">版本 <span class="num">{{ version }}</span>　生效日期 <span class="num">{{ effectiveDate }}</span></p>
    </header>
    <div class="body"><slot /></div>
  </article>
</template>

<style scoped>
.legal { max-width: 860px; margin: 0 auto; padding: 48px var(--gutter) 96px; }
.head { padding-bottom: 16px; border-bottom: var(--stroke-line) solid var(--c-ink); }
h1 { font-size: var(--fs-3xl); line-height: 1.15; }
.meta { margin-top: 12px; font-size: 14px; color: var(--c-text-2); }
.body { margin-top: 32px; font-size: 16px; line-height: 1.9; color: var(--c-text); }
.body :deep(h2) { margin: 36px 0 10px; font-size: 19px; color: var(--c-ink); }
.body :deep(p) { margin-bottom: 10px; }
.body :deep(ol), .body :deep(ul) { margin: 0 0 10px 1.6em; }
.body :deep(ol) { list-style: decimal; }
.body :deep(ul) { list-style: disc; }
.body :deep(li) { margin-bottom: 4px; }
.body :deep(strong) { color: var(--c-ink); }
.body :deep(a) { color: var(--c-link); text-decoration: underline; text-underline-offset: 3px; }
@media (max-width: 599px) { .body { font-size: 15px; } .legal { padding-top: 32px; } }
</style>
