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
  <section class="faq">
    <div class="faq-list">
      <div v-for="(f, i) in faqs" :key="i" class="faq-item" :class="{ active: open === i }">
        <h2>
          <button
            :id="`faq-q-${i}`"
            type="button"
            class="faq-question"
            :aria-expanded="open === i"
            :aria-controls="`faq-a-${i}`"
            @click="toggle(i)"
          >
            <span class="q-no num" aria-hidden="true">Q{{ i + 1 }}</span>
            <span class="q-text">{{ f.q }}</span>
            <svg class="arrow" viewBox="0 0 16 16" aria-hidden="true"><path d="M3 6l5 5 5-5" /></svg>
          </button>
        </h2>
        <div :id="`faq-a-${i}`" class="faq-answer" role="region" :aria-labelledby="`faq-q-${i}`">
          <p>{{ f.a }}</p>
        </div>
      </div>
      <p class="faq-contact">
        还有其他问题？欢迎致电 <a :href="`tel:${company.phone}`" class="num">{{ company.phoneDisplay }}</a>，与方案工程师直接沟通。
      </p>
    </div>
  </section>
</template>

<style scoped>
.faq { max-width: var(--wide-w); margin: 0 auto; padding: 0 var(--gutter) 96px; }
.faq-list { max-width: 920px; border-top: var(--stroke-line) solid var(--c-ink); }
.faq-item { border-bottom: 1px solid var(--c-line); }
.faq-question {
  display: grid;
  grid-template-columns: 48px 1fr 24px;
  align-items: center;
  gap: 12px;
  width: 100%;
  min-height: 72px;
  padding: 18px 0;
  font-size: 18px;
  font-weight: 700;
  line-height: 1.5;
  text-align: left;
  background: none;
  border: 0;
}
.faq-question:hover .q-text { text-decoration: underline; text-underline-offset: 5px; }
.q-no { font-size: 18px; font-weight: 700; color: var(--c-text-3); }
.active .q-no { color: var(--c-ink); }
.arrow { width: 18px; height: 18px; fill: none; stroke: var(--c-ink); stroke-width: 2; transition: transform 0.3s var(--ease-out); }
.active .arrow { transform: rotate(180deg); }
/* 用 grid-template-rows 0fr→1fr 做高度动画，答案再长也不会被截断 */
.faq-answer { display: grid; grid-template-rows: 0fr; transition: grid-template-rows 0.35s var(--ease-out); }
.faq-answer > p { overflow: hidden; padding: 0 36px 0 60px; font-size: 16px; line-height: 1.85; color: var(--c-text-2); }
.active .faq-answer { grid-template-rows: 1fr; }
.active .faq-answer > p { padding-bottom: 24px; }
.faq-contact { padding-top: 32px; font-size: 16px; color: var(--c-text-2); }
.faq-contact a { font-size: 1.2em; font-weight: 700; color: var(--c-ink); text-decoration: underline; text-underline-offset: 4px; }
@media (max-width: 767px) {
  .faq-question { grid-template-columns: 36px 1fr 20px; font-size: 16px; }
  .q-no { font-size: 16px; }
  .faq-answer > p { padding: 0 0 0 48px; font-size: 15px; }
}
</style>
