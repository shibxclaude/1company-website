<script setup>
import { ref, computed } from 'vue'
import NetworkMap from '../components/NetworkMap.vue'
import SectionTitle from '../components/SectionTitle.vue'
import PriceTag from '../components/PriceTag.vue'
import LineBadge from '../components/LineBadge.vue'
import { useSeo } from '../composables/useSeo.js'
import { useCatalogStore } from '../stores/catalog.js'
import { serviceAreas, company, history, SITE_URL } from '../data/site.js'
import { useSiteStore } from '../stores/site.js'
import { lineOf } from '../utils/lines.js'

const site = useSiteStore()

// 方案列表由 App.vue 统一加载（预渲染时取数，浏览器里刷新）
const catalog = useCatalogStore()
const solutions = computed(() => catalog.solutions.map((s, i) => ({ ...s, line: lineOf(i) })))
// 线网图与线路目录联动：悬停或聚焦某条线路，图上其余线路变淡
const hot = ref(null)

// 沿线历程：取几个节点，完整内容在发展历程页
const MILESTONES = ['2015', '2017', '2018', '2019', '2021', '2026']
const milestones = history.filter((h) => MILESTONES.includes(h.year))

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
        <h1 class="display">让分散的数据，<br />汇成一张网</h1>
        <p class="lede">一零科技为公安、政务与城市治理建设数据融合、物联网和大数据平台。卡口、社区、派出所、物联感知与政务数据，在指挥中心汇成一张网。</p>
        <div class="cta">
          <a href="#lines" class="btn">查看方案与价格</a>
          <RouterLink to="/price" class="btn btn--ghost">价格公示</RouterLink>
        </div>
        <p class="hotline">
          <span>咨询电话</span>
          <a :href="`tel:${company.phone}`" class="num">{{ company.phoneDisplay }}</a>
        </p>
      </div>
      <div class="hero-map">
        <NetworkMap :solutions="catalog.solutions" :hot="hot" @hover="hot = $event" />
      </div>
    </div>
  </section>

  <section id="lines" class="section lines-section">
    <SectionTitle highlight="线路与价格" tip="每套解决方案是一条线路。价格公开，无需注册即可在线下单，支持微信扫码支付。">
      <template #aside><RouterLink to="/price">查看完整价格公示</RouterLink></template>
    </SectionTitle>
    <ul class="lines" @mouseleave="hot = null">
      <li
        v-for="s in solutions"
        :key="s.slug"
        class="line-row"
        :style="{ '--lc': s.line.color }"
        @mouseenter="hot = s.slug"
        @focusin="hot = s.slug"
      >
        <LineBadge :line="s.line" class="row-badge" />
        <div class="row-main">
          <h3><RouterLink :to="`/solutions/${s.slug}`">{{ s.name }}</RouterLink></h3>
          <p class="row-meta">
            <span>{{ s.categoryName }}</span>
            <span v-if="s.recommended === 1" class="rec">推荐</span>
          </p>
          <p v-if="s.summary" class="row-sum">{{ s.summary }}</p>
        </div>
        <div class="row-price">
          <PriceTag :price="s.minPrice" :unit="s.priceUnit" :from="s.multipleVersions" />
        </div>
        <div class="row-actions">
          <RouterLink :to="`/solutions/${s.slug}`" class="detail">了解详情</RouterLink>
          <RouterLink :to="`/solutions/${s.slug}#buy`" class="btn btn--sm">{{ site.shopEnabled ? '立即购买' : '咨询购买' }}</RouterLink>
        </div>
      </li>
    </ul>
    <p v-if="!solutions.length" class="lines-empty">
      方案与价格正在加载。也可以直接查看<RouterLink to="/price" class="text-link">价格公示</RouterLink>，或致电 <a :href="`tel:${company.phone}`" class="num">{{ company.phoneDisplay }}</a>。
    </p>
  </section>

  <section class="section areas-section">
    <SectionTitle highlight="服务领域" tip="八个站点，覆盖政务、警务与智慧城市的主要场景。" />
    <ol class="areas">
      <li v-for="(a, i) in serviceAreas" :key="a.name">
        <span class="area-no num">{{ String(i + 1).padStart(2, '0') }}</span>
        <span class="area-name">{{ a.name }}</span>
      </li>
    </ol>
  </section>

  <section class="section history-section">
    <SectionTitle highlight="沿线十一年" tip="2015 年成立于北京海淀，从首批软件著作权到多地公安与政务的数据平台。">
      <template #aside><RouterLink to="/about/history">完整发展历程</RouterLink></template>
    </SectionTitle>
    <ol class="milestones">
      <li v-for="m in milestones" :key="m.year">
        <time class="m-year" :datetime="m.year">{{ m.year }}</time>
        <p v-for="(e, j) in m.events" :key="j">{{ e }}</p>
      </li>
    </ol>
  </section>

  <section class="section partners-section">
    <SectionTitle highlight="合作伙伴" tip="公安、政务、高校与云服务等领域的合作单位，按拼音排序，排名不分先后。" />
    <div class="partners" tabindex="0" role="region" aria-label="合作伙伴名单（可横向滚动）">
      <img src="/images/hezuo.png" alt="合作伙伴：公安部第一、二、三研究所，多省公安厅，清华大学、中国人民公安大学，阿里云、腾讯云、百度、京东，中国电信、中国移动、中国联通等" width="1920" height="611" loading="lazy" />
    </div>
    <p class="partners-note"><a href="/images/hezuo.png" target="_blank" rel="noopener" class="text-link">查看合作伙伴名单原图</a></p>
  </section>

  <section class="band">
    <div class="band-inner">
      <div>
        <h2 class="display">需要定制开发或批量采购？</h2>
        <p>工作日 9:00–18:00，直接与方案工程师沟通需求、部署环境与报价。</p>
      </div>
      <a class="band-call" :href="`tel:${company.phone}`">
        <span>致电</span>
        <strong class="num">{{ company.phoneDisplay }}</strong>
      </a>
    </div>
  </section>
</template>

<style scoped>
/* ---------- 首屏：站台大字 + 线网图 ---------- */
.hero { border-bottom: 1px solid var(--c-line); }
.hero-inner {
  display: grid;
  grid-template-columns: minmax(0, 5fr) minmax(0, 7fr);
  align-items: center;
  gap: 48px;
  max-width: var(--wide-w);
  margin: 0 auto;
  padding: 56px var(--gutter) 64px;
}
.hero h1 { font-size: var(--fs-hero); line-height: 1.08; }
.lede { margin-top: 24px; max-width: 26em; font-size: 18px; line-height: 1.8; color: var(--c-text-2); }
.cta { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 32px; }
.hotline { display: flex; align-items: baseline; gap: 12px; margin-top: 28px; font-size: 14px; color: var(--c-text-2); }
.hotline a { font-size: 24px; font-weight: 700; color: var(--c-ink); }
.hotline a:hover { text-decoration: underline; text-underline-offset: 4px; }
.hero-map { min-width: 0; }

/* ---------- 线路目录 ---------- */
.lines { max-width: var(--wide-w); margin: 0 auto; padding: 0 var(--gutter); }
.line-row {
  position: relative;
  display: grid;
  grid-template-columns: 56px minmax(0, 1fr) 220px auto;
  gap: 24px;
  align-items: center;
  padding: 24px 16px 24px 0;
  border-bottom: 1px solid var(--c-line);
  transition: background-color 0.2s var(--ease-out);
}
/* 悬停：整行铺一层白，底边换成这条线路的颜色 */
.line-row::after {
  content: '';
  position: absolute;
  left: 0;
  right: 0;
  bottom: -1px;
  height: var(--stroke-line);
  background: var(--lc);
  transform: scaleX(0);
  transform-origin: left;
  transition: transform 0.35s var(--ease-out);
}
.line-row:hover, .line-row:focus-within { background: var(--c-surface); }
.line-row:hover::after, .line-row:focus-within::after { transform: none; }
.row-badge { justify-self: center; height: 30px; min-width: 40px; font-size: 17px; }
.row-main h3 { font-size: 20px; line-height: 1.4; }
.row-main h3 a:hover { text-decoration: underline; text-underline-offset: 4px; }
.row-meta { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 12px; margin-top: 4px; font-size: 14px; color: var(--c-text-2); }
.rec { padding: 0 6px; font-size: 13px; font-weight: 600; line-height: 22px; color: var(--c-ink); border: 1.5px solid var(--c-ink); border-radius: var(--radius-sm); }
.row-sum { margin-top: 6px; max-width: 42em; font-size: 15px; color: var(--c-text-2); }
.row-price { justify-self: end; text-align: right; }
.row-actions { display: flex; align-items: center; gap: 18px; }
.detail { font-size: 15px; font-weight: 600; color: var(--c-ink); text-decoration: underline; text-underline-offset: 4px; white-space: nowrap; }
.detail:hover { text-decoration-thickness: 2px; }
.lines-empty { max-width: var(--wide-w); margin: 0 auto; padding: 8px var(--gutter); font-size: 16px; color: var(--c-text-2); }
.lines-empty a.num { font-weight: 700; color: var(--c-ink); }

/* ---------- 服务领域：一条线上的八个站点 ---------- */
.areas-section { background: var(--c-surface); }
.areas {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  row-gap: 40px;
  max-width: var(--wide-w);
  margin: 0 auto;
  padding: 0 var(--gutter);
}
.areas li { position: relative; display: flex; flex-direction: column; gap: 6px; padding-top: 36px; padding-right: 16px; }
.areas li::before {
  content: '';
  position: absolute;
  left: 0;
  right: 0;
  top: 9px;
  height: var(--stroke-line);
  background: var(--c-ink);
}
.areas li:nth-child(4n)::before { right: auto; width: 24px; }
.areas li::after {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  width: 24px;
  height: 24px;
  background: #fff;
  border: 5px solid var(--c-ink);
  border-radius: 50%;
}
.area-no { font-size: 16px; font-weight: 700; color: var(--c-text-3); }
.area-name { font-size: 19px; font-weight: 700; line-height: 1.4; color: var(--c-ink); }

/* ---------- 沿线历程 ---------- */
.milestones {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  max-width: var(--wide-w);
  margin: 0 auto;
  padding: 0 var(--gutter);
}
.milestones li { position: relative; padding: 40px 20px 0 0; }
.milestones li::before { content: ''; position: absolute; left: 0; right: 0; top: 8px; height: 5px; background: var(--line-1); }
.milestones li::after { content: ''; position: absolute; left: 0; top: 0; width: 21px; height: 21px; background: #fff; border: 4px solid var(--line-1); border-radius: 50%; }
.m-year { display: block; font-size: 32px; font-weight: 700; line-height: 1; color: var(--c-ink); }
.milestones p { margin-top: 10px; font-size: 14px; line-height: 1.7; color: var(--c-text-2); }

/* ---------- 合作伙伴 ---------- */
.partners-section { background: var(--c-surface); }
.partners { max-width: var(--wide-w); margin: 0 auto; padding: 0 var(--gutter); overflow-x: auto; -webkit-overflow-scrolling: touch; }
/* 原图里的单位名字很小，至少按 1600 宽显示，窄屏横向滑动 */
.partners img { display: block; width: 100%; min-width: 1600px; }
@media (min-width: 1280px) { .partners img { min-width: 0; } }
.partners-note { max-width: var(--wide-w); margin: 16px auto 0; padding: 0 var(--gutter); font-size: 15px; }

/* ---------- 咨询横幅 ---------- */
.band { color: var(--c-on-ink); background: var(--c-ink); }
.band-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px 48px;
  flex-wrap: wrap;
  max-width: var(--wide-w);
  margin: 0 auto;
  padding: 64px var(--gutter);
}
.band h2 { font-size: var(--fs-2xl); color: #fff; }
.band p { margin-top: 10px; font-size: 16px; color: var(--c-on-ink-2); }
.band-call {
  display: inline-flex;
  align-items: baseline;
  gap: 12px;
  padding: 14px 24px;
  color: var(--c-ink);
  background: var(--c-paper);
  border-radius: var(--radius-sm);
  transition: background-color 0.15s, color 0.15s;
}
.band-call span { font-size: 16px; font-weight: 600; }
.band-call strong { font-size: 30px; font-weight: 700; line-height: 1; }
.band-call:hover { color: #fff; background: var(--line-1); }

@media (max-width: 1099px) {
  .hero-inner { grid-template-columns: 1fr; gap: 32px; padding-top: 40px; }
  .line-row { grid-template-columns: 56px minmax(0, 1fr) auto; }
  .row-actions { grid-column: 2 / -1; }
  .milestones { grid-template-columns: repeat(3, 1fr); row-gap: 36px; }
}
@media (max-width: 767px) {
  .hero-inner { padding: 28px var(--gutter) 40px; }
  .lede { font-size: 16px; }
  .cta .btn { flex: 1; }
  .line-row { grid-template-columns: 44px minmax(0, 1fr); gap: 8px 14px; align-items: start; padding: 20px 0; }
  .row-badge { height: 26px; min-width: 36px; font-size: 15px; margin-top: 2px; }
  .row-main h3 { font-size: 18px; }
  .row-sum { display: none; }
  .row-price { grid-column: 2; justify-self: start; text-align: left; }
  .row-actions { grid-column: 2; }
  .areas { grid-template-columns: repeat(2, 1fr); row-gap: 32px; }
  .areas li:nth-child(4n)::before { right: 0; width: auto; }
  .areas li:nth-child(2n)::before { right: auto; width: 24px; }
  .area-name { font-size: 17px; }
  /* 窄屏：历程改为竖线 */
  .milestones { grid-template-columns: 1fr; row-gap: 0; }
  .milestones li { padding: 0 0 28px 40px; }
  .milestones li::before { left: 8px; right: auto; top: 0; bottom: 0; width: 5px; height: auto; }
  .milestones li:last-child::before { bottom: auto; height: 12px; }
  .m-year { font-size: 26px; }
  .band-inner { padding: 48px var(--gutter); }
  .band-call strong { font-size: 26px; }
}
</style>
