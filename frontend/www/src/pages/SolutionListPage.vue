<script setup>
// 解决方案列表：分类筛选、关键字搜索、价格展示、立即购买。数据来自接口（App.vue 已统一加载）。
import { ref, computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import PageBanner from '../components/PageBanner.vue'
import PriceTag from '../components/PriceTag.vue'
import StateBlock from '../components/StateBlock.vue'
import LineBadge from '../components/LineBadge.vue'
import { lineOf } from '../utils/lines.js'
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
  // 线路编号按完整列表分配，筛选后编号不变
  return catalog.solutions.map((s, i) => ({ ...s, line: lineOf(i) })).filter(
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
  <section class="list-section">
    <div class="toolbar">
      <div class="segments" role="tablist" aria-label="分类">
        <button type="button" role="tab" :aria-selected="active === ''" @click="active = ''">全部</button>
        <button
          v-for="c in catalog.categories"
          :key="c.code"
          type="button"
          role="tab"
          :aria-selected="active === c.code"
          @click="active = c.code"
        >
          {{ c.name }}
        </button>
      </div>
      <label class="search">
        <span class="sr-only">搜索解决方案</span>
        <svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="8.5" cy="8.5" r="6" /><path d="M13 13l5 5" /></svg>
        <input v-model="keyword" type="search" class="input" placeholder="搜索方案名称或简介" maxlength="30" />
      </label>
    </div>

    <StateBlock
      :loading="!catalog.solutions.length && !catalog.error"
      :error="!catalog.solutions.length ? catalog.error || '' : ''"
      :empty="!list.length"
      :empty-text="keyword.trim() ? `没有找到包含「${keyword.trim()}」的解决方案` : '该分类下暂无解决方案'"
      @retry="catalog.loadList({ force: true })"
    >
      <template #empty>
        <button type="button" class="btn btn--ghost btn--sm" @click="active = ''; keyword = ''">查看全部解决方案</button>
      </template>
      <ul class="grid">
        <li v-for="s in list" :key="s.slug" class="card" :style="{ '--lc': s.line.color }">
          <RouterLink :to="`/solutions/${s.slug}`" class="cover" tabindex="-1" aria-hidden="true">
            <img :src="s.mainImage" alt="" width="380" height="244" loading="lazy" />
          </RouterLink>
          <div class="body">
            <p class="meta">
              <LineBadge :line="s.line" />
              <span>{{ s.categoryName }}</span>
              <span v-if="s.recommended === 1" class="rec">推荐</span>
            </p>
            <h3><RouterLink :to="`/solutions/${s.slug}`">{{ s.name }}</RouterLink></h3>
            <p class="summary">{{ s.summary }}</p>
            <div class="foot">
              <PriceTag :price="s.minPrice" :original-price="s.multipleVersions ? null : s.minOriginalPrice" :unit="s.priceUnit" :from="s.multipleVersions" />
              <div class="actions">
                <RouterLink :to="`/solutions/${s.slug}`" class="detail">详情</RouterLink>
                <RouterLink :to="`/solutions/${s.slug}#buy`" class="btn btn--sm">{{ site.shopEnabled ? '立即购买' : '咨询购买' }}</RouterLink>
              </div>
            </div>
          </div>
        </li>
      </ul>
    </StateBlock>
    <p class="price-link"><RouterLink to="/price" class="text-link">查看价格公示（全部版本与增值服务价目）</RouterLink></p>
  </section>
</template>

<style scoped>
.list-section { max-width: var(--wide-w); margin: 0 auto; padding: 0 var(--gutter) 96px; }
.toolbar {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  padding: 16px 0;
  margin-bottom: 32px;
  border-top: var(--stroke-line) solid var(--c-ink);
  border-bottom: 1px solid var(--c-line);
}
.search { position: relative; display: block; width: 280px; }
.search svg { position: absolute; left: 12px; top: 50%; width: 18px; height: 18px; margin-top: -9px; fill: none; stroke: var(--c-text-2); stroke-width: 2; pointer-events: none; }
.search .input { min-height: 40px; padding-left: 38px; font-size: 15px; }
.grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 40px 28px;
}
/* 卡片：图片顶边是这条线路的颜色 */
.card { display: flex; flex-direction: column; }
.cover {
  position: relative;
  display: block;
  aspect-ratio: 380 / 244;
  overflow: hidden;
  background: #e2e4de;
  border-top: var(--stroke-line) solid var(--lc);
}
.cover img { width: 100%; height: 100%; object-fit: cover; transition: transform 0.5s var(--ease-out); }
.card:hover .cover img { transform: scale(1.03); }
.body { display: flex; flex: 1; flex-direction: column; padding-top: 16px; }
.meta { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 10px; font-size: 14px; color: var(--c-text-2); }
.rec { padding: 0 6px; font-size: 13px; font-weight: 600; line-height: 22px; color: var(--c-ink); border: 1.5px solid var(--c-ink); border-radius: var(--radius-sm); }
.body h3 { margin-top: 10px; font-size: 20px; line-height: 1.4; }
.body h3 a:hover { text-decoration: underline; text-underline-offset: 4px; }
.summary { flex: 1; margin: 8px 0 18px; font-size: 15px; line-height: 1.75; color: var(--c-text-2); }
.foot { display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; padding-top: 14px; border-top: 1px solid var(--c-line); }
.actions { display: flex; align-items: center; gap: 14px; }
.detail { font-size: 15px; font-weight: 600; color: var(--c-ink); text-decoration: underline; text-underline-offset: 4px; }
.price-link { margin-top: 48px; font-size: 15px; }
@media (max-width: 1023px) { .grid { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 639px) {
  .grid { grid-template-columns: 1fr; gap: 36px; }
  .search { width: 100%; }
  .search .input { font-size: 16px; }
}
</style>
