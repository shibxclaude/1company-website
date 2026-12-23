<script setup>
import { computed } from 'vue'
import EcoTreeHero from '../components/EcoTreeHero.vue'
import SectionTitle from '../components/SectionTitle.vue'
import PriceTag from '../components/PriceTag.vue'
import PixelIcon from '../components/PixelIcon.vue'
import { useSeo } from '../composables/useSeo.js'
import { useCatalogStore } from '../stores/catalog.js'
import { serviceAreas, partners, company, SITE_URL } from '../data/site.js'
import { useSiteStore } from '../stores/site.js'

const site = useSiteStore()

// 方案列表由 App.vue 统一加载（预渲染时取数，浏览器里刷新）
const catalog = useCatalogStore()
const solutions = computed(() => catalog.solutions)

useSeo({
  title: '',
  description: `${company.name}（${company.shortName}），国家高新技术企业。${company.description}`,
  jsonLd: {
    '@context': 'https://schema.org',
    '@type': 'Organization',
    name: company.name,
    alternateName: company.shortName,
    url: SITE_URL,
    logo: `${SITE_URL}/images/downlogo.png`,
    foundingDate: company.foundingDate,
    address: {
      '@type': 'PostalAddress',
      streetAddress: '上地信息路1号2号楼2104',
      addressLocality: '海淀区',
      addressRegion: '北京',
      postalCode: '100085',
      addressCountry: 'CN',
    },
    contactPoint: { '@type': 'ContactPoint', telephone: `+86-${company.phone}`, contactType: 'sales', availableLanguage: ['Chinese'] },
    description: company.description,
    award: '国家高新技术企业认证',
  },
})
</script>

<template>
  <section class="hero">
    <div class="hero-inner">
      <div class="hero-copy">
        <h1>让分散的数据，<br />汇成一张网</h1>
        <p class="lede">一零科技为公安、政务与城市治理提供数据融合、物联网和大数据平台，从数据采集、融合到实战应用一站交付。</p>
        <div class="cta">
          <RouterLink to="/solutions" class="btn btn-primary">查看解决方案与价格</RouterLink>
          <RouterLink to="/price" class="btn btn-ghost">价格公示</RouterLink>
        </div>
        <dl class="facts">
          <div><dt>成立</dt><dd class="num">2015</dd></div>
          <div><dt>资质</dt><dd>国家高新技术企业</dd></div>
          <div><dt>在线可购</dt><dd><span class="num">{{ solutions.length || 6 }}</span> 套解决方案</dd></div>
        </dl>
      </div>
      <div class="hero-map">
        <EcoTreeHero />
      </div>
    </div>
  </section>

  <section class="section">
    <SectionTitle highlight="服务领域" tip="应用数字化、智能化、信息化能力，覆盖政务、警务与智慧城市的主要场景" />
    <ul class="areas">
      <li v-for="a in serviceAreas" :key="a.name">
        <PixelIcon :name="a.pixel" />
        <span>{{ a.name }}</span>
      </li>
    </ul>
  </section>

  <section class="section section--alt">
    <SectionTitle highlight="解决方案与价格" tip="价格公开，无需注册即可在线下单，支持微信扫码支付">
      <template #aside><RouterLink to="/price">查看完整价格公示</RouterLink></template>
    </SectionTitle>
    <ul class="recs">
      <li v-for="s in solutions" :key="s.slug" class="rec">
        <RouterLink :to="`/solutions/${s.slug}`" class="rec-thumb" tabindex="-1" aria-hidden="true">
          <img :src="s.mainImage" alt="" width="200" height="128" loading="lazy" />
        </RouterLink>
        <div class="rec-main">
          <p class="rec-cat">{{ s.categoryName }}<span v-if="s.recommended === 1" class="rec-flag">推荐</span></p>
          <h3><RouterLink :to="`/solutions/${s.slug}`">{{ s.name }}</RouterLink></h3>
          <p class="rec-sum">{{ s.summary }}</p>
        </div>
        <div class="rec-side">
          <PriceTag :price="s.minPrice" :unit="s.priceUnit" :from="s.multipleVersions" />
          <div class="rec-actions">
            <RouterLink :to="`/solutions/${s.slug}`" class="link">了解详情</RouterLink>
            <RouterLink :to="`/solutions/${s.slug}#buy`" class="btn btn-ghost">{{ site.shopEnabled ? '立即购买' : '咨询购买' }}</RouterLink>
          </div>
        </div>
      </li>
    </ul>
  </section>

  <section class="section">
    <SectionTitle highlight="合作伙伴" tip="公安、政务、高校与云服务等领域的合作单位，按拼音排序，排名不分先后" />
    <ul class="partners">
      <li v-for="p in partners" :key="p">{{ p }}</li>
    </ul>
  </section>

  <section class="band">
    <div class="band-inner">
      <div>
        <h2>需要定制开发或批量采购？</h2>
        <p>工作日 9:00–18:00 直接与方案工程师沟通需求、部署环境与报价。</p>
      </div>
      <a class="btn btn-primary" :href="`tel:${company.phone}`">致电 <span class="num">{{ company.phoneDisplay }}</span></a>
    </div>
  </section>
</template>

<style scoped>
.hero-inner, .areas, .recs, .partners, .band { max-width: var(--wide-w); margin: 0 auto; padding: 0 var(--gutter); }

/* ---------- 首屏 ---------- */
.hero-inner { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); align-items: center; gap: 40px 32px; padding-top: var(--page-top); }
.hero h1 { font-size: var(--fs-hero); line-height: 1.25; }
.lede { margin-top: 24px; max-width: 28em; font-size: 17px; line-height: 1.75; color: var(--c-text-2); }
.cta { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 32px; }
.facts { display: flex; flex-wrap: wrap; gap: 16px 40px; margin-top: 48px; }
.facts dt { font-size: 13px; color: var(--c-text-3); }
.facts dd { margin-top: 2px; }
.hero-map { min-width: 0; }

/* ---------- 服务领域 ---------- */
.areas { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 32px 24px; }
.areas li { display: flex; align-items: center; gap: 16px; font-size: var(--fs-md); font-weight: 500; line-height: 1.4; }

/* ---------- 解决方案目录 ---------- */
.recs { margin-top: -24px; }
.rec { display: grid; grid-template-columns: 176px minmax(0, 1fr) auto; gap: 20px 28px; align-items: center; padding: 24px 0; border-bottom: 1px solid var(--c-line); }
.rec-thumb { display: block; overflow: hidden; aspect-ratio: 176 / 112; border-radius: var(--radius-sm); background: var(--c-raise); }
.rec-thumb img { width: 100%; height: 100%; object-fit: cover; filter: saturate(0.55) brightness(0.85); transition: filter 0.2s ease-out; }
.rec:hover .rec-thumb img { filter: none; }
.rec-cat { display: flex; align-items: center; gap: 10px; font-size: 13px; color: var(--c-text-3); }
.rec-flag { padding: 0 6px; font-size: 12px; line-height: 20px; color: var(--c-brand); border-radius: var(--radius-sm); box-shadow: inset 0 0 0 1px var(--c-brand); }
.rec h3 { margin-top: 4px; font-size: var(--fs-lg); line-height: 1.45; }
.rec h3 a:hover { color: var(--c-brand); }
.rec-sum { margin-top: 6px; max-width: 36em; font-size: var(--fs-sm); line-height: 1.75; color: var(--c-text-2); }
.rec-side { display: flex; flex-direction: column; align-items: flex-end; gap: 12px; }
.rec-actions { display: flex; align-items: center; gap: 20px; }
.link { font-size: var(--fs-sm); line-height: 44px; color: var(--c-text-2); }
.link:hover { color: var(--c-text); }

/* ---------- 合作伙伴 ---------- */
.partners { columns: 4 210px; column-gap: 24px; font-size: 13px; line-height: 1.5; color: var(--c-text-2); }
.partners li { padding: 5px 0; break-inside: avoid; }

/* ---------- 咨询横幅 ---------- */
.band { padding-top: var(--section-gap); }
.band-inner { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 24px; padding: 32px; background: var(--c-panel); border: 1px solid var(--c-line); border-radius: var(--radius); }
.band h2 { font-size: var(--fs-xl); line-height: 1.4; }
.band p { margin-top: 8px; color: var(--c-text-2); }

@media (max-width: 991px) { .hero-inner { grid-template-columns: minmax(0, 1fr); } }
@media (max-width: 767px) {
  .areas { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px 12px; }
  .areas li { gap: 10px; font-size: 15px; }
  .rec { grid-template-columns: minmax(0, 1fr); }
  .rec-thumb { aspect-ratio: 16 / 9; }
  .rec-side { flex-direction: row; flex-wrap: wrap; justify-content: space-between; align-items: center; }
  .partners { columns: 2; column-gap: 16px; }
}
</style>
