<script setup>
import { useHead } from '@unhead/vue'
import { company } from '../data/site.js'

useHead({ title: `页面不存在 - ${company.name}`, meta: [{ name: 'robots', content: 'noindex' }] })
</script>

<template>
  <section class="nf">
    <!-- 断开的线路：线路走到这里中断 -->
    <svg class="broken" viewBox="0 0 400 60" aria-hidden="true">
      <path d="M0 30 H170" />
      <path d="M230 30 H400" class="faded" />
      <circle cx="170" cy="30" r="11" />
    </svg>
    <h1 class="display">此站不存在 <span class="code num">404</span></h1>
    <p class="tip">您访问的页面可能已经删除，或地址有误。</p>
    <div class="links">
      <RouterLink to="/" class="btn">返回首页</RouterLink>
      <RouterLink to="/solutions" class="btn btn--ghost">查看解决方案</RouterLink>
    </div>
  </section>
</template>

<style scoped>
.nf { max-width: var(--wide-w); margin: 0 auto; padding: 80px var(--gutter) 120px; }
.broken { display: block; width: min(400px, 100%); height: auto; }
.broken path { fill: none; stroke: var(--c-ink); stroke-width: 8; }
.broken .faded { stroke: #c9cbc5; stroke-dasharray: 10 8; }
.broken circle { fill: #fff; stroke: var(--c-ink); stroke-width: 5; }
.code { margin-left: 8px; font-size: 0.6em; font-weight: 700; color: var(--c-text-3); }
h1 { margin-top: 32px; font-size: var(--fs-3xl); }
.tip { margin-top: 12px; font-size: 17px; color: var(--c-text-2); }
.links { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 32px; }
</style>
