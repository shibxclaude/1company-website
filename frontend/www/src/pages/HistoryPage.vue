<script setup>
import PageBanner from '../components/PageBanner.vue'
import { useSeo } from '../composables/useSeo.js'
import { history } from '../data/site.js'

useSeo({
  title: '发展历程',
  description: '一零科技发展历程：2015年成立，2017年获国家高新技术企业证书，深耕公安、政务、营商环境、物联网等领域。',
})
</script>

<template>
  <PageBanner title="发展历程" subtitle="从 2015 年获得首批软件著作权，到服务多地公安与政务部门的数据平台。" :parent="{ label: '关于我们', to: '/about' }" />
  <section class="section">
    <ol class="timeline">
      <li v-for="h in history" :key="h.year">
        <div class="card">
          <time class="year">{{ h.year }}</time>
          <p v-for="(e, j) in h.events" :key="j">{{ e }}</p>
        </div>
      </li>
    </ol>
  </section>
</template>

<style scoped>
.timeline { max-width: var(--wide-w); margin: 0 auto; padding: 0 var(--gutter); }
.timeline li { padding: 24px 0; border-top: 1px solid var(--c-line); }
.timeline li:last-child { border-bottom: 1px solid var(--c-line); }
.card { display: grid; grid-template-columns: 160px minmax(0, 1fr); gap: 4px 24px; align-items: baseline; }
.year { font-size: var(--fs-xl); font-weight: 500; line-height: 1.3; color: var(--c-brand); }
.card p { grid-column: 2; max-width: var(--measure); color: var(--c-text-2); }
@media (max-width: 767px) { .card { grid-template-columns: 72px minmax(0, 1fr); gap: 4px 16px; } .timeline li { padding: 16px 0; } }
</style>
