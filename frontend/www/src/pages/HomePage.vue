<script setup>
import { ref, computed } from 'vue'
import EcoTreeHero from '../components/EcoTreeHero.vue'
import { partners } from '../data/partners.js'
import PriceTag from '../components/PriceTag.vue'
import { useSeo } from '../composables/useSeo.js'
import { useCatalogStore } from '../stores/catalog.js'
import { serviceAreas, company, SITE_URL } from '../data/site.js'
import { useSiteStore } from '../stores/site.js'

const site = useSiteStore()

// 方案列表由 App.vue 统一加载（预渲染时取数，浏览器里刷新）
const catalog = useCatalogStore()
const solutions = computed(() => catalog.solutions)
const retrying = ref(false)

async function retryCatalog() {
  retrying.value = true
  try {
    await catalog.loadList({ force: true })
  } finally {
    retrying.value = false
  }
}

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
  <section class="hero" aria-labelledby="hero-title">
    <div class="hero-copy">
      <h1 id="hero-title">让分散的数据，<span>汇成一张网</span></h1>
      <p>为公安、政务与城市治理<span>提供数据融合与物联网解决方案</span></p>
      <div class="actions">
        <RouterLink to="/solutions" class="pill primary">探索解决方案</RouterLink>
        <RouterLink to="/price" class="pill">价格公示</RouterLink>
      </div>
    </div>
    <picture>
      <source media="(max-width: 734px)" srcset="/images/city-network-small.webp" />
      <img src="/images/city-network.webp" width="2021" height="778" alt="" fetchpriority="high" />
    </picture>
  </section>

  <section class="section services" aria-labelledby="services-title">
    <div class="container">
      <div class="section-head">
        <h2 id="services-title">服务领域</h2>
        <RouterLink to="/products" class="more">了解技术能力</RouterLink>
      </div>
      <ul class="areas">
        <li v-for="area in serviceAreas" :key="area.name">
          <svg width="44" height="44" aria-hidden="true"><use :href="area.icon" /></svg>
          {{ area.name }}
        </li>
      </ul>
    </div>
  </section>

  <section class="section section--alt" aria-labelledby="solutions-title">
    <div class="container">
      <div class="section-head">
        <h2 id="solutions-title">解决方案与价格</h2>
        <RouterLink to="/price" class="more">全部价格</RouterLink>
      </div>
      <template v-if="solutions.length">
        <p class="intro">
          共 {{ solutions.length }} 套方案，{{ site.shopEnabled ? '支持免注册下单和微信扫码支付。' : '可致电咨询部署与报价。' }}
        </p>
        <ul class="solutions">
          <li v-for="solution in solutions" :key="solution.slug" class="solution">
            <RouterLink :to="`/solutions/${solution.slug}`" class="cover" tabindex="-1" aria-hidden="true">
              <img :src="solution.mainImage" alt="" width="380" height="228" loading="lazy" />
            </RouterLink>
            <div class="details">
              <p class="category">{{ solution.categoryName }}<span v-if="solution.recommended === 1">推荐</span></p>
              <h3><RouterLink :to="`/solutions/${solution.slug}`">{{ solution.name }}</RouterLink></h3>
              <p class="summary">{{ solution.summary }}</p>
              <PriceTag :price="solution.minPrice" :unit="solution.priceUnit" :from="solution.multipleVersions" />
              <div class="actions">
                <RouterLink :to="`/solutions/${solution.slug}#buy`" class="pill primary">
                  {{ site.shopEnabled ? '立即购买' : '咨询购买' }}<span class="sr-only">{{ solution.name }}</span>
                </RouterLink>
                <RouterLink :to="`/solutions/${solution.slug}`" class="more">了解详情<span class="sr-only">{{ solution.name }}</span></RouterLink>
              </div>
            </div>
          </li>
        </ul>
      </template>
      <div v-else class="catalog-state" role="status">
        <template v-if="catalog.error">
          方案列表暂时无法加载
          <button type="button" class="pill" :disabled="retrying" @click="retryCatalog">
            {{ retrying ? '正在加载…' : '重新加载' }}
          </button>
        </template>
        <template v-else>{{ catalog.loadedAt.list ? '暂无上架的解决方案' : '正在加载解决方案…' }}</template>
      </div>
    </div>
  </section>

  <EcoTreeHero />

  <section class="section company" aria-labelledby="company-title">
    <div class="container">
      <div class="section-head">
        <h2 id="company-title">关于一零科技</h2>
        <RouterLink to="/about" class="more">公司简介</RouterLink>
      </div>
      <p class="intro">一零科技成立于 {{ company.foundingDate.slice(0, 4) }} 年，总部位于北京，是国家高新技术企业。我们与公安机关、政务部门、高校和云服务商合作，为城市治理提供软件与技术服务。</p>
      <details class="partners">
        <summary>合作伙伴</summary>
        <p>按拼音排序，排名不分先后</p>
        <ul>
          <li v-for="name in partners" :key="name">{{ name }}</li>
        </ul>
      </details>
    </div>
  </section>

  <section class="section section--alt contact" aria-labelledby="contact-title">
    <h2 id="contact-title">定制开发与批量采购</h2>
    <p>工作日 9:00–18:00，可与方案工程师沟通需求、部署环境与报价。</p>
    <a class="pill primary" :href="site.telHref">致电 {{ site.servicePhone }}</a>
  </section>
</template>

<style scoped>
h1, h2, h3 { font-weight: 600; letter-spacing: -0.02em; line-height: 1.2; }
h2 { font-size: clamp(28px, 3.4vw, 40px); }
.hero { text-align: center; }
.hero-copy {
  position: relative;
  padding: calc(var(--header-h) + clamp(52px, 5vw, 80px)) 16px 0;
}
h1 { font-size: clamp(40px, 4.6vw, 64px); }
.hero p { margin: 14px auto 26px; font-size: clamp(19px, 1.65vw, 24px); line-height: 1.5; color: #424245; }
.actions { display: flex; align-items: center; gap: 16px; }
.hero .actions { justify-content: center; }
/* 把按钮放在天际线上方的留白里，保留底部完整的光轨。 */
picture { display: block; margin-top: clamp(-150px, 405px - 38vw, -4.6vw); }
picture img { display: block; width: 100%; }

.pill, .more {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 44px;
  color: var(--c-brand);
  font-size: 17px;
  line-height: 1.4;
}
.pill {
  padding: 10px 23px;
  border: 1px solid var(--c-brand);
  border-radius: 999px;
  background: transparent;
  transition: transform 0.15s, background-color 0.2s, color 0.2s;
}
.primary, .pill:hover { color: white; background: var(--c-brand); }
.primary:hover { background: var(--c-brand-strong); border-color: var(--c-brand-strong); }
.pill:active { transform: scale(0.95); }
.more { gap: 6px; }
.more::after {
  content: '';
  width: 0.43em;
  height: 0.43em;
  border: solid currentColor;
  border-width: 1.5px 1.5px 0 0;
  transform: rotate(45deg);
}
.more:hover { text-decoration: underline; text-underline-offset: 3px; }
.section-head { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 4px 20px; }
.intro, .contact p { margin-top: 14px; color: var(--c-text-2); font-size: 17px; }

.services { padding-top: 64px; }
.areas {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 48px 16px;
  margin-top: 48px;
}
.areas li { display: grid; justify-items: center; align-content: start; gap: 14px; font-size: 18px; font-weight: 600; }
.areas svg {
  fill: none;
  stroke: var(--c-brand);
  stroke-width: 1.65;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.solutions {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 24px;
  margin-top: 36px;
}
.solution {
  display: flex;
  flex-direction: column;
  border-radius: 18px;
  background: white;
  overflow-wrap: anywhere;
}
.cover { border-radius: 18px 18px 0 0; overflow: hidden; }
.cover img { width: 100%; aspect-ratio: 5 / 3; object-fit: cover; transition: transform 0.4s; }
.cover:hover img { transform: scale(1.025); }
.details { display: flex; flex-direction: column; flex: 1; padding: 24px; }
.category { color: var(--c-text-2); font-size: 14px; }
.category span { margin-left: 12px; font-weight: 600; color: var(--c-ink); }
.details h3 { text-wrap: balance; margin-top: 6px; font-size: 22px; line-height: 1.4; }
.details h3 a:hover { color: var(--c-brand); }
.summary { flex: 1; margin: 10px 0 24px; color: var(--c-text-2); }
.details .actions { margin-top: 18px; gap: 22px; flex-wrap: wrap; }
.details .pill, .details .more { font-size: 15px; }
.details .pill { padding: 8px 19px; }
.catalog-state { display: flex; align-items: center; gap: 16px; flex-wrap: wrap; margin-top: 28px; color: var(--c-text-2); }
.catalog-state button { font-size: 15px; }
.catalog-state button:disabled { opacity: 0.6; cursor: wait; }

.company .intro { max-width: 42em; }
.partners { margin-top: 40px; border-block: 1px solid #d2d2d7; }
.partners summary {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 4px 20px 0;
  cursor: pointer;
  font-size: 21px;
  font-weight: 600;
  list-style: none;
}
.partners summary::-webkit-details-marker { display: none; }
.partners summary::after {
  content: '';
  width: 12px;
  height: 12px;
  border: solid var(--c-text-2);
  border-width: 0 2px 2px 0;
  transform: translateY(-3px) rotate(45deg);
}
.partners[open] summary::after { transform: translateY(3px) rotate(225deg); }
.partners p { color: var(--c-text-2); font-size: 14px; }
.partners ul { columns: 4 240px; column-gap: 32px; margin: 24px 0; }
.partners li { break-inside: avoid; padding-bottom: 10px; }
.contact { padding-inline: 20px; text-align: center; text-wrap: balance; }
.contact .pill { margin-top: 24px; }

@media (max-width: 1068px) {
  .areas li { font-size: 16px; }
  .solutions { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 767px) {
  .container { padding-inline: clamp(16px, 6vw, 22px); }
  .hero-copy { padding-top: calc(var(--header-h) + 48px); }
  .hero p { font-size: 18px; }
  picture { margin-top: -24px; }
  picture img { height: 320px; object-fit: cover; object-position: 58% bottom; }
  .pill, .more { font-size: 16px; }
  .pill { padding: 10px 20px; }
  .section-head .more { font-size: 14px; }
  .intro, .contact p { font-size: 16px; text-wrap: pretty; }
  .services { padding-top: 44px; }
  .areas { grid-template-columns: repeat(2, 1fr); margin-top: 32px; gap: 32px 8px; }
  .areas li { font-size: 15px; gap: 10px; text-align: center; }
  .areas svg { width: 36px; height: 36px; }
  .solutions { gap: 16px; margin-top: 24px; }
  .details { padding: 20px; }
  .details h3 { font-size: 20px; }
  .partners { margin-top: 28px; }
}
@media (max-width: 640px) {
  h1 { font-size: clamp(36px, 10.6vw, 46px); }
  .hero-copy span { display: block; }
  .hero p { margin: 18px auto 24px; }
  .solutions { grid-template-columns: minmax(0, 1fr); }
}
@media (max-width: 419px) {
  .hero p { font-size: 17px; }
  .hero .actions { gap: 12px; }
  .hero .pill { padding-inline: 16px; }
  .section-head { gap: 0 12px; }
  h2 { font-size: clamp(22px, 6.6vw, 25px); }
  .areas { gap: 32px 0; }
  .areas li { font-size: 14px; text-wrap: balance; }
}
@media (prefers-reduced-motion: reduce) {
  .pill:active, .cover:hover img { transform: none; }
}
</style>
