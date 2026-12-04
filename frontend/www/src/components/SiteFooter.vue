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
        <img class="logo" src="/images/logo-ink.png" alt="一零科技" width="150" height="42" loading="lazy" />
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
        <p class="addr">{{ company.address }}</p>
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
/* 页脚是线网的终点：顶部一条墨黑主干，下面是站务信息 */
.site-footer {
  font-size: 15px;
  color: var(--c-text-2);
  background: #ecede8;
  border-top: var(--stroke-trunk) solid var(--c-ink);
}
.top {
  display: grid;
  grid-template-columns: 1.5fr 1fr 1fr 1.4fr;
  gap: 40px;
  max-width: var(--wide-w);
  margin: 0 auto;
  padding: 56px var(--gutter) 44px;
}
.logo { display: block; width: 150px; height: 42px; }
.brand p { margin-top: 18px; max-width: 24em; line-height: 1.8; }
.col { display: flex; flex-direction: column; align-items: flex-start; gap: 8px; }
.col h2 { margin-bottom: 8px; font-size: 15px; font-weight: 700; color: var(--c-ink); }
.col a { color: var(--c-ink); }
.col a:hover { text-decoration: underline; text-underline-offset: 4px; }
.phone { font-size: 30px; font-weight: 700; line-height: 1.2; letter-spacing: 0.01em; }
.addr { font-size: 14px; }
.qrcodes { display: flex; gap: 14px; margin-top: 8px; }
.qrcodes figure { margin: 0; font-size: 13px; text-align: center; }
.qrcodes img { display: block; width: 84px; height: 84px; padding: 4px; object-fit: cover; background: #fff; border: 1.5px solid var(--c-ink); }
.qrcodes figcaption { margin-top: 4px; }
.bottom {
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 8px 24px;
  max-width: var(--wide-w);
  margin: 0 auto;
  padding: 18px var(--gutter) calc(18px + env(safe-area-inset-bottom));
  font-size: 14px;
  border-top: 1px solid #c9cbc5;
}
.beian { display: flex; flex-wrap: wrap; gap: 8px 20px; }
.beian a { display: inline-flex; align-items: center; gap: 6px; color: var(--c-ink); }
.beian a:hover { text-decoration: underline; text-underline-offset: 4px; }
.icp { text-decoration: underline; text-underline-offset: 4px; }
.beian img { width: 16px; height: 18px; }

@media (max-width: 1023px) {
  .top { grid-template-columns: 1fr 1fr; }
}
@media (max-width: 599px) {
  .top { gap: 32px 16px; padding: 44px var(--gutter) 32px; }
  .brand, .contact { grid-column: 1 / -1; }
  .bottom { flex-direction: column; }
}
</style>
