<script setup>
import PageBanner from '../components/PageBanner.vue'
import CredentialIcon from '../components/CredentialIcon.vue'
import { useSeo } from '../composables/useSeo.js'
import { aboutParagraphs, credentials } from '../data/site.js'

useSeo({
  title: '公司简介',
  description:
    '北京一零科技有限公司成立于2015年，国家高新技术企业，研发团队以博士、硕士为主，从事物联网技术应用、平台架构设计、大数据分析和云计算服务研发。',
})
</script>

<template>
  <PageBanner title="公司简介" subtitle="2015 年成立于北京海淀，国家高新技术企业。" />
  <section class="about">
    <div class="intro">
      <p v-for="(p, i) in aboutParagraphs" :key="i">{{ p }}</p>
    </div>
    <h2 class="creds-title display">资质与知识产权</h2>
    <ul class="creds">
      <li v-for="c in credentials" :key="c.name">
        <CredentialIcon :name="c.icon" />
        <span>{{ c.name }}</span>
      </li>
    </ul>
    <p class="more"><RouterLink to="/about/history" class="text-link">查看发展历程</RouterLink></p>
  </section>
</template>

<style scoped>
.about { max-width: var(--wide-w); margin: 0 auto; padding: 0 var(--gutter) 96px; }
.intro { padding-top: 32px; border-top: var(--stroke-line) solid var(--c-ink); }
.intro p { max-width: 40em; font-size: 19px; line-height: 1.95; color: var(--c-text); }
.intro p + p { margin-top: 16px; }
.creds-title { margin-top: 72px; padding-bottom: 12px; font-size: var(--fs-xl); border-bottom: var(--stroke-line) solid var(--c-ink); }
.creds { display: grid; grid-template-columns: repeat(4, 1fr); }
.creds li { display: flex; align-items: center; gap: 16px; padding: 28px 16px 28px 0; font-size: 18px; font-weight: 700; color: var(--c-ink); border-bottom: 1px solid var(--c-line); }
.more { margin-top: 32px; font-size: 16px; }
@media (max-width: 767px) {
  .intro p { font-size: 16px; }
  .creds { grid-template-columns: 1fr 1fr; }
  .creds li { flex-direction: column; align-items: flex-start; gap: 10px; font-size: 16px; }
}
</style>
