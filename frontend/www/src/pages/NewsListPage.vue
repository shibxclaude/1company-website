<script setup>
// 新闻动态列表：后台维护，接口提供。第一页在预渲染时取数，翻页在浏览器加载。
import { ref, onMounted, onServerPrefetch } from 'vue'
import PageBanner from '../components/PageBanner.vue'
import StateBlock from '../components/StateBlock.vue'
import { useSeo } from '../composables/useSeo.js'
import { api, ssrApiAvailable } from '../api/http.js'
import { useNewsStore } from '../stores/news.js'

const store = useNewsStore()
const loading = ref(false)
const error = ref('')

async function load(page = 1) {
  if (!ssrApiAvailable()) return
  loading.value = true
  error.value = ''
  try {
    const r = await api.newsPage(page, 10)
    store.list = page === 1 ? r.list : [...store.list, ...r.list]
    store.total = r.total
    store.page = page
    store.loaded = true
  } catch (e) {
    error.value = e.message
    if (import.meta.env.SSR) throw e
  } finally {
    loading.value = false
  }
}
onServerPrefetch(() => load(1))
onMounted(() => load(1))

const day = (t) => (t ? t.slice(0, 10) : '')

useSeo({ title: '新闻动态', description: '一零科技新闻动态：公司新闻、项目进展与行业资讯。' })
</script>

<template>
  <PageBanner title="新闻动态" subtitle="公司新闻与项目进展。" />
  <section class="news-section">
    <StateBlock
      :loading="!store.loaded && (loading || !error)"
      :error="!store.list.length ? error : ''"
      :empty="store.loaded && !store.list.length"
      empty-text="暂无新闻，敬请关注。"
      @retry="load(1)"
    >
      <ul class="list">
        <li v-for="n in store.list" :key="n.id">
          <RouterLink :to="`/news/${n.id}`" class="item">
            <time :datetime="day(n.publishedAt)" class="date">{{ day(n.publishedAt) }}</time>
            <div class="txt">
              <h2><span v-if="n.top" class="top">置顶</span>{{ n.title }}</h2>
              <p v-if="n.summary">{{ n.summary }}</p>
            </div>
            <img v-if="n.cover" :src="n.cover" alt="" loading="lazy" class="cover" width="200" height="128" />
          </RouterLink>
        </li>
      </ul>
      <p v-if="store.list.length < store.total" class="more">
        <button type="button" class="btn btn--ghost" :disabled="loading" @click="load(store.page + 1)">{{ loading ? '加载中…' : '加载更多' }}</button>
      </p>
    </StateBlock>
  </section>
</template>

<style scoped>
.news-section { max-width: var(--wide-w); margin: 0 auto; padding: 0 var(--gutter) 96px; }
.list { max-width: 980px; border-top: var(--stroke-line) solid var(--c-ink); }
.item { display: grid; grid-template-columns: 120px 1fr auto; gap: 24px; align-items: start; padding: 24px 0; border-bottom: 1px solid var(--c-line); }
.item:hover h2 { text-decoration: underline; text-underline-offset: 5px; }
.date { padding-top: 3px; font-size: 17px; font-weight: 600; color: var(--c-text-2); }
.txt { min-width: 0; }
h2 { font-size: 19px; line-height: 1.5; }
.top { margin-right: 8px; padding: 0 6px; font-size: 13px; line-height: 22px; color: var(--c-on-ink); background: var(--c-ink); border-radius: var(--radius-sm); vertical-align: 2px; }
.txt p { margin-top: 8px; font-size: 15px; line-height: 1.8; color: var(--c-text-2); }
.cover { width: 200px; height: 128px; object-fit: cover; background: #e2e4de; }
.more { margin-top: 32px; }
@media (max-width: 767px) {
  .item { grid-template-columns: 1fr; gap: 8px; }
  .cover { grid-row: 1; width: 100%; height: auto; aspect-ratio: 200 / 128; }
  h2 { font-size: 17px; }
}
</style>
