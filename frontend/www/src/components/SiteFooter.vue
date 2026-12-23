<script setup>
import { company, nav } from '../data/site.js'
import { useSiteStore } from '../stores/site.js'

const site = useSiteStore()

const year = new Date().getFullYear()
const siteMap = nav
</script>

<template>
  <footer class="site-footer">
    <div class="top">
      <div class="brand">
        <img class="logo" src="/images/logo.svg" alt="一零科技" width="62" height="41" loading="lazy" />
        <p>{{ company.description }}</p>
      </div>

      <nav class="col sitemap" aria-label="网站地图">
        <h2>网站导航</h2>
        <RouterLink v-for="item in siteMap" :key="item.key" :to="item.to">{{ item.label }}</RouterLink>
      </nav>

      <nav class="col legal" aria-label="服务与协议">
        <h2>购买与服务</h2>
        <RouterLink to="/price">价格公示</RouterLink>
        <RouterLink to="/agreement/purchase">产品购买服务协议</RouterLink>
        <RouterLink to="/agreement/privacy">隐私政策</RouterLink>
        <RouterLink v-if="site.shopEnabled" to="/user/orders">订单查询</RouterLink>
      </nav>

      <div class="col contact">
        <h2>联系我们</h2>
        <a :href="`tel:${company.phone}`" class="phone num">{{ company.phoneDisplay }}</a>
        <p>{{ company.address }}</p>
        <div class="qrcodes">
          <figure><img src="/images/ewm.png" alt="联系我们二维码" width="136" height="157" loading="lazy" /><figcaption>联系试用</figcaption></figure>
          <figure><img src="/images/gzh.png" alt="公众号二维码" width="165" height="161" loading="lazy" /><figcaption>关注公众号</figcaption></figure>
        </div>
      </div>
    </div>

    <div class="bottom">
      <p>©{{ year }} {{ company.name }} 版权所有</p>
      <p class="beian">
        <a :href="company.icp.url" target="_blank" rel="noopener noreferrer" class="icp">{{ company.icp.text }}</a>
        <a :href="company.police.url" target="_blank" rel="noopener noreferrer" class="police">
          <img src="/images/beian.png" alt="" width="16" height="18" />{{ company.police.text }}
        </a>
      </p>
    </div>
  </footer>
</template>

<style scoped>
.site-footer { font-size: 14px; color: var(--c-text-2); }
.top, .bottom { max-width: var(--wide-w); margin: 0 auto; padding: 0 var(--gutter); }
.top { position: relative; display: grid; grid-template-columns: 1.3fr 1fr 1fr 1.3fr; gap: 40px 32px; padding-top: 40px; }
.top::before, .bottom::before { content: ''; display: block; position: absolute; top: 0; left: var(--gutter); right: var(--gutter); height: 1px; background: var(--c-line); }
.logo { display: block; width: 62px; height: 41px; }
.brand p { margin-top: 16px; max-width: 26em; font-size: 13px; line-height: 1.8; }
.col { display: flex; flex-direction: column; align-items: flex-start; gap: 4px; }
.col h2 { margin-bottom: 6px; font-size: 13px; color: var(--c-text-3); }
.col a { line-height: 30px; }
.col a:hover { color: var(--c-text); }
.col .phone { font-size: 20px; font-weight: 500; color: var(--c-text); }
.contact p { font-size: 13px; }
.qrcodes { display: flex; gap: 16px; margin-top: 12px; }
.qrcodes figure { text-align: center; font-size: 12px; color: var(--c-text-3); }
.qrcodes img { display: block; width: 84px; height: 84px; object-fit: contain; border-radius: var(--radius-sm); background: var(--c-white); }
.qrcodes figcaption { margin-top: 6px; }
.bottom { position: relative; display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px 24px; margin-top: 40px; padding-top: 20px; padding-bottom: 32px; font-size: 13px; color: var(--c-text-3); }
.beian { display: flex; flex-wrap: wrap; gap: 8px 20px; color: var(--c-text-2); }
.beian a { display: inline-flex; align-items: center; gap: 6px; text-decoration: underline; text-decoration-color: var(--c-line-2); text-underline-offset: 3px; }
.beian a:hover { color: var(--c-text); }
.beian img { width: 14px; height: 16px; }
@media (max-width: 991px) { .top { grid-template-columns: 1fr 1fr; } }
@media (max-width: 599px) { .brand, .contact { grid-column: 1 / -1; } .bottom { flex-direction: column; } }
</style>
