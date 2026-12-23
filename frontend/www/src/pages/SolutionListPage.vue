<script setup>
// 解决方案列表：分类筛选、关键字搜索、价格展示、立即购买。数据来自接口（App.vue 已统一加载）。
import { ref, computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import PageBanner from '../components/PageBanner.vue'
import PriceTag from '../components/PriceTag.vue'
import StateBlock from '../components/StateBlock.vue'
import { useSeo } from '../composables/useSeo.js'
import { useCatalogStore } from '../stores/catalog.js'
import { useSiteStore } from '../stores/site.js'

const site = useSiteStore()

const catalog = useCatalogStore()
const route = useRoute()
const router = useRouter()

const active = ref(typeof route.query.category === 'string' ? route.query.category : '')
const keyword = ref(typeof route.query.q === 'string' ? route.query.q : '')

const list = computed(() => {
  const kw = keyword.value.trim().toLowerCase()
  return catalog.solutions.filter(
    (s) =>
      (!active.value || s.categoryCode === active.value) &&
      (!kw || [s.name, s.subtitle, s.summary].some((t) => t && t.toLowerCase().includes(kw))),
  )
})

watch([active, keyword], () => {
  const query = {}
  if (active.value) query.category = active.value
  if (keyword.value.trim()) query.q = keyword.value.trim()
  router.replace({ query })
})

useSeo({
  title: '解决方案',
  description: computed(() =>
    catalog.solutions.length
      ? `一零科技解决方案与价格：${catalog.solutions.map((s) => s.name).join('、')}。支持在线下单、微信支付。`
      : '一零科技解决方案：公安警务、政务服务、开发平台，价格公开，支持在线下单。',
  ),
})
</script>

<template>
  <PageBanner title="解决方案" subtitle="深入公安、政务与城市治理的实战场景。价格公开透明，支持在线下单、微信扫码支付。" />
  <section class="section">

    <div class="toolbar">
      <div class="tabs" role="tablist" aria-label="分类">
        <button type="button" role="tab" :aria-selected="active === ''" :class="{ on: active === '' }" @click="active = ''">全部</button>
        <button
          v-for="c in catalog.categories"
          :key="c.code"
          type="button"
          role="tab"
          :aria-selected="active === c.code"
          :class="{ on: active === c.code }"
          @click="active = c.code"
        >
          {{ c.name }}
        </button>
      </div>
      <label class="search">
        <span class="sr-only">搜索解决方案</span>
        <input v-model="keyword" type="search" placeholder="搜索解决方案" maxlength="30" />
      </label>
    </div>

    <StateBlock
      :loading="!catalog.solutions.length && !catalog.error"
      :error="!catalog.solutions.length ? catalog.error || '' : ''"
      :empty="!list.length"
      empty-text="没有找到匹配的解决方案"
      @retry="catalog.loadList({ force: true })"
    >
      <ul class="grid">
        <li v-for="s in list" :key="s.slug" class="card">
          <RouterLink :to="`/solutions/${s.slug}`" class="cover">
            <img :src="s.mainImage" :alt="s.name" width="380" height="244" loading="lazy" />
            <span v-if="s.recommended === 1" class="badge">推荐</span>
          </RouterLink>
          <div class="body">
            <span class="cat">{{ s.categoryName }}</span>
            <h3><RouterLink :to="`/solutions/${s.slug}`">{{ s.name }}</RouterLink></h3>
            <p class="summary">{{ s.summary }}</p>
            <div class="foot">
              <PriceTag :price="s.minPrice" :original-price="s.multipleVersions ? null : s.minOriginalPrice" :unit="s.priceUnit" :from="s.multipleVersions" />
              <div class="actions">
                <RouterLink :to="`/solutions/${s.slug}`" class="detail">详情</RouterLink>
                <RouterLink :to="`/solutions/${s.slug}#buy`" class="buy">{{ site.shopEnabled ? '立即购买' : '咨询购买' }}</RouterLink>
              </div>
            </div>
          </div>
        </li>
      </ul>
    </StateBlock>
    <p class="price-link"><RouterLink to="/price">查看价格公示（全部版本与增值服务价目）</RouterLink></p>
  </section>
</template>

<style scoped>
.toolbar {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  max-width: var(--wide-w);
  margin: 0 auto 32px;
  padding: 0 var(--gutter);
}
.tabs { display: flex; flex-wrap: wrap; gap: 8px; }
.tabs button:hover { color: var(--c-text); }
.tabs button {
  min-width: 88px;
  min-height: 44px;
  padding: 0 20px;
  color: var(--c-text-2);
  background: var(--c-raise);
  border: 1px solid var(--c-line);
  border-radius: var(--radius-sm);
}
.tabs button.on { color: var(--c-on-brand); background: var(--c-brand); border-color: var(--c-brand); }
.search input {
  width: 240px;
  height: 44px;
  padding: 0 16px;
  font-size: 14px;
  border: 1px solid var(--c-field-line);
  border-radius: var(--radius-sm);
}
.search input:focus { border-color: var(--c-brand); }
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 300px), 1fr));
  gap: 24px;
  max-width: var(--wide-w);
  margin: 0 auto;
  padding: 0 var(--gutter);
}
.card {
  display: flex;
  flex-direction: column;
  overflow: hidden;
  background: var(--c-panel);
  border-radius: var(--radius);
  border: 1px solid var(--c-line);
  transition: border-color 0.15s ease-out;
}
.card:hover { border-color: var(--c-line-2); }
.cover img { filter: saturate(0.55) brightness(0.85); transition: filter 0.2s ease-out; }
.card:hover .cover img { filter: none; }
.cover { position: relative; display: block; aspect-ratio: 380 / 244; overflow: hidden; background: var(--c-raise); }
.cover img { width: 100%; height: 100%; object-fit: cover; }
.badge { position: absolute; top: 10px; left: 10px; padding: 2px 10px; font-size: 12px; color: var(--c-on-brand); background: var(--c-brand); border-radius: var(--radius-sm); }
.body { display: flex; flex: 1; flex-direction: column; padding: 16px 20px 20px; }
.cat { font-size: 13px; color: var(--c-text-3); }
.body h3 { margin-top: 4px; font-size: 18px; line-height: 1.4; }
.body h3 a:hover { color: var(--c-brand); }
.summary { flex: 1; margin: 10px 0 16px; font-size: 14px; line-height: 1.8; color: var(--c-text-2); }
.foot { display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; }
.actions { display: flex; gap: 8px; }
.detail, .buy { display: inline-flex; align-items: center; min-height: 40px; padding: 0 16px; font-size: 14px; font-weight: 500; border-radius: var(--radius-sm); white-space: nowrap; }
.detail { color: var(--c-text); background: var(--c-raise); box-shadow: inset 0 0 0 1px var(--c-line-2); }
.buy { color: var(--c-on-brand); background: var(--c-brand); }
.buy:hover { background: var(--c-brand-strong); }
.price-link { max-width: var(--wide-w); margin: 32px auto 0; padding: 0 var(--gutter); }
.price-link a { color: var(--c-brand); }
@media (max-width: 599px) {
  .tabs button { min-width: 0; padding: 0 14px; font-size: 14px; }
  .search, .search input { width: 100%; }
}
</style>
