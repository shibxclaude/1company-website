<script setup>
import { ref } from 'vue'
import PageBanner from '../components/PageBanner.vue'
import { useSeo } from '../composables/useSeo.js'
import { faqs, company } from '../data/site.js'

const open = ref(0)
function toggle(i) {
  open.value = open.value === i ? -1 : i
}

useSeo({
  title: '常见问题',
  description: '关于一零科技产品与服务的常见问题：服务领域、派出所多维数据融合平台、物联网平台部署、二次开发周期、成功案例与合作方式。',
  jsonLd: {
    '@context': 'https://schema.org',
    '@type': 'FAQPage',
    mainEntity: faqs.map((f) => ({ '@type': 'Question', name: f.q, acceptedAnswer: { '@type': 'Answer', text: f.a } })),
  },
})
</script>

<template>
  <PageBanner title="常见问题" subtitle="关于一零科技产品与服务的常见疑问。" />
  <section class="section">
    <div class="faq-list">
      <div v-for="(f, i) in faqs" :key="i" class="faq-item" :class="{ active: open === i }">
        <h3>
          <button
            :id="`faq-q-${i}`"
            type="button"
            class="faq-question"
            :aria-expanded="open === i"
            :aria-controls="`faq-a-${i}`"
            @click="toggle(i)"
          >
            <span>{{ f.q }}</span>
            <svg class="arrow" viewBox="0 0 12 12" shape-rendering="crispEdges" aria-hidden="true"><path d="M0 5h12v2H0z" /><path class="v" d="M5 0h2v12H5z" /></svg>
          </button>
        </h3>
        <div :id="`faq-a-${i}`" class="faq-answer" role="region" :aria-labelledby="`faq-q-${i}`">
          <p>{{ f.a }}</p>
        </div>
      </div>
      <p class="faq-contact">
        还有其他问题？欢迎 <a :href="`tel:${company.phone}`">电话咨询</a> 或通过官网联系我们的团队
      </p>
    </div>
  </section>
</template>

<style scoped>
.faq-list { max-width: var(--wide-w); margin: 0 auto; padding: 0 var(--gutter); }
.faq-item { border-top: 1px solid var(--c-line); }
.faq-item:last-of-type { border-bottom: 1px solid var(--c-line); }
.faq-question { display: flex; justify-content: space-between; align-items: center; gap: 16px; width: 100%; min-height: 64px; padding: 16px 0; font-size: 17px; font-weight: 500; text-align: left; background: none; border: 0; }
.faq-question:hover { color: var(--c-brand); }
.arrow { flex: none; width: 12px; height: 12px; margin-right: 4px; fill: var(--c-brand); }
.arrow .v { transition: opacity 0.15s ease-out; }
.active .arrow .v { opacity: 0; }
/* 用 grid-template-rows 0fr→1fr 做高度动画，答案再长也不会被截断 */
.faq-answer { display: grid; grid-template-rows: 0fr; transition: grid-template-rows 0.25s ease-out; }
.faq-answer > p { max-width: var(--measure); overflow: hidden; line-height: 1.8; color: var(--c-text-2); }
.active .faq-answer { grid-template-rows: 1fr; }
.active .faq-answer > p { padding-bottom: 24px; }
.faq-contact { padding-top: 32px; color: var(--c-text-2); }
.faq-contact a { color: var(--c-brand); text-decoration: underline; text-underline-offset: 3px; }
@media (max-width: 767px) { .faq-question { font-size: var(--fs-md); } }
</style>
