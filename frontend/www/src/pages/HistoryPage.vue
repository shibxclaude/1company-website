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
  <section class="history">
    <!-- 历程画成一条竖向线路，每年一站，最新一年是终点站 -->
    <ol class="timeline">
      <li v-for="h in history" :key="h.year">
        <time class="year" :datetime="h.year">{{ h.year }}</time>
        <div class="events">
          <p v-for="(e, j) in h.events" :key="j">{{ e }}</p>
        </div>
      </li>
    </ol>
  </section>
</template>

<style scoped>
.history { max-width: var(--wide-w); margin: 0 auto; padding: 0 var(--gutter) 96px; }
.timeline { position: relative; max-width: 880px; border-top: var(--stroke-line) solid var(--c-ink); padding-top: 40px; }
.timeline li { position: relative; display: grid; grid-template-columns: 120px 1fr; gap: 24px; padding: 0 0 36px 52px; }
.timeline li::before { content: ''; position: absolute; left: 10px; top: 0; bottom: 0; width: 6px; background: var(--line-1); }
.timeline li:first-child::before { top: 14px; }
.timeline li:last-child::before { bottom: auto; height: 14px; }
.timeline li::after {
  content: '';
  position: absolute;
  left: 0;
  top: 3px;
  width: 26px;
  height: 26px;
  background: #fff;
  border: 5px solid var(--line-1);
  border-radius: 50%;
}
.timeline li:last-child::after { background: var(--line-1); box-shadow: 0 0 0 3px var(--c-paper), 0 0 0 5px var(--line-1); }
.year { font-size: 34px; font-weight: 700; line-height: 1; color: var(--c-ink); }
.events p { font-size: 17px; line-height: 1.75; color: var(--c-text); }
.events p + p { margin-top: 6px; }
@media (max-width: 767px) {
  .timeline li { grid-template-columns: 1fr; gap: 6px; padding-left: 44px; }
  .year { font-size: 28px; }
  .events p { font-size: 16px; }
}
</style>
