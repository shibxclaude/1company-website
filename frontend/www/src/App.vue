<script setup>
import { computed, onMounted, onServerPrefetch } from 'vue'
import { useHead } from '@unhead/vue'
import { useRouter, useRoute } from 'vue-router'
import SiteHeader from './components/SiteHeader.vue'
import SiteFooter from './components/SiteFooter.vue'
import { useCatalogStore } from './stores/catalog.js'
import { useUserStore } from './stores/user.js'
import { useSiteStore } from './stores/site.js'
import ShopClosed from './components/ShopClosed.vue'
import { setUnauthorizedHandler } from './api/http.js'

useHead({ htmlAttrs: { lang: 'zh-CN' } })

const catalog = useCatalogStore()
const user = useUserStore()
const router = useRouter()
const route = useRoute()
const pageClass = computed(() => ({ 'is-home': route.name === 'home' }))
const site = useSiteStore()

// 导航下拉、首页、页脚都要用到方案列表：预渲染时取一次，浏览器里再刷新到最新
onServerPrefetch(() => Promise.all([catalog.loadList(), site.load()]))
onMounted(() => {
  catalog.loadList({ force: true })
  site.load().then(() => site.shopEnabled && user.restore())
  setUnauthorizedHandler(() => {
    user.logout()
    const path = router.currentRoute.value
    if (path.path.startsWith('/user')) router.replace({ path: '/user/login', query: { redirect: path.fullPath } })
  })
})
</script>

<template>
  <SiteHeader :class="pageClass" />
  <main id="main" :class="pageClass">
    <!-- 在线购买未开放：下单、支付、登录、用户中心页面显示提示；配置取回之前不渲染，避免闪现 -->
    <template v-if="route.meta.shop && !site.shopEnabled">
      <ShopClosed v-if="site.loaded" />
    </template>
    <RouterView v-else />
  </main>
  <SiteFooter :class="pageClass" />
</template>

<style>
/* 首页专用，避免改动其他页面的深色导航和交易页配色。 */
.is-home {
  --header-h: 52px;
  --c-ink: #1d1d1f;
  --c-brand: #06c;
  --c-brand-strong: #0071e3;
  --c-paper: #f5f5f7;
  --c-text-2: #606065;
  --c-price: var(--c-ink);
  --font-num: -apple-system, BlinkMacSystemFont, 'Segoe UI', var(--font-base);
  font-family: var(--font-num);
  color: var(--c-ink);
}
#main.is-home { padding-bottom: 0; }
</style>
