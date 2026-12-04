<script setup>
// 在线购买与会员服务未开放时，下单、支付、登录注册、用户中心页面显示此提示
import { useHead } from '@unhead/vue'
import { useSiteStore } from '../stores/site.js'

const site = useSiteStore()
useHead({ meta: [{ name: 'robots', content: 'noindex' }] })
</script>

<template>
  <section class="closed" role="status">
    <h1 class="display">在线购买暂未开放</h1>
    <p>在线下单、支付与用户中心暂未开放。如需购买或了解报价，请致电 <a :href="site.telHref" class="num">{{ site.servicePhone }}</a>，我们将为您安排。</p>
    <div class="links">
      <RouterLink to="/solutions" class="btn">查看解决方案</RouterLink>
      <RouterLink to="/price" class="btn btn--ghost">价格公示</RouterLink>
    </div>
  </section>
</template>

<style scoped>
.closed { max-width: 720px; margin: 0 auto; padding: 96px var(--gutter) 120px; }
h1 { padding-bottom: 14px; font-size: var(--fs-3xl); border-bottom: var(--stroke-line) solid var(--c-ink); }
p { margin-top: 20px; font-size: 17px; line-height: 1.8; color: var(--c-text-2); }
p a { font-size: 1.15em; font-weight: 700; color: var(--c-ink); white-space: nowrap; text-decoration: underline; text-underline-offset: 4px; }
.links { margin-top: 32px; display: flex; gap: 12px; flex-wrap: wrap; }
</style>
