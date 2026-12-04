<script setup>
// 解决方案详情：图集轮播、富文本详情、版本选择（价格联动）、购买数量、增值服务、金额汇总、交付与服务说明、立即购买。
import { ref, computed, watch, onMounted, onServerPrefetch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import PageBanner from '../components/PageBanner.vue'
import ImageGallery from '../components/ImageGallery.vue'
import PriceTag from '../components/PriceTag.vue'
import QtyInput from '../components/QtyInput.vue'
import StateBlock from '../components/StateBlock.vue'
import NotFoundPage from './NotFoundPage.vue'
import { useSeo } from '../composables/useSeo.js'
import { useCatalogStore } from '../stores/catalog.js'
import { useSiteStore } from '../stores/site.js'
import { estimateTotal, formatCents } from '../utils/money.js'
import { lineBySlug } from '../utils/lines.js'

const route = useRoute()
const site = useSiteStore()
const router = useRouter()
const catalog = useCatalogStore()

const slug = computed(() => String(route.params.slug))
const solution = computed(() => catalog.details[slug.value])
const loading = ref(false)
const line = computed(() => lineBySlug(catalog.solutions, slug.value))
const loadError = ref('')

async function load(force) {
  loading.value = solution.value === undefined
  loadError.value = ''
  try {
    await catalog.loadDetail(slug.value, { force })
  } catch (e) {
    loadError.value = e.message
  } finally {
    loading.value = false
  }
}
onServerPrefetch(() => catalog.loadDetail(slug.value))
// 浏览器里总是再取一次最新数据：后台改价后，即使访问的是预渲染页面也能看到新价格
onMounted(() => load(true))
watch(slug, () => load(false))

// ---------- 购买选项 ----------
const versionId = ref(null)
const quantity = ref(1)
const picked = ref({}) // serviceId -> 数量（0 表示未选）

watch(
  solution,
  (s) => {
    if (!s) return
    if (!s.versions.some((v) => v.id === versionId.value)) versionId.value = s.versions[0]?.id ?? null
    const next = {}
    s.services.forEach((sv) => { next[sv.id] = picked.value[sv.id] || 0 })
    picked.value = next
  },
  { immediate: true },
)

const version = computed(() => solution.value?.versions.find((v) => v.id === versionId.value) || null)
const selectedServices = computed(() =>
  (solution.value?.services || []).filter((s) => picked.value[s.id] > 0).map((s) => ({ ...s, quantity: picked.value[s.id] })),
)
const totalCents = computed(() => estimateTotal(version.value, quantity.value, selectedServices.value))

function toggleService(id, checked) {
  picked.value = { ...picked.value, [id]: checked ? Math.max(1, picked.value[id] || 1) : 0 }
}
function setServiceQty(id, n) {
  picked.value = { ...picked.value, [id]: n }
}

function buy() {
  if (!version.value) return
  router.push({
    path: '/order/confirm',
    query: {
      slug: slug.value,
      v: version.value.id,
      q: quantity.value,
      s: selectedServices.value.map((s) => `${s.id}:${s.quantity}`).join(',') || undefined,
    },
  })
}

useSeo({
  title: computed(() => (solution.value ? solution.value.name : solution.value === null ? '页面不存在' : '解决方案')),
  description: computed(() => {
    const s = solution.value
    if (!s) return ''
    const min = s.versions.length ? Math.min(...s.versions.map((v) => Number(v.price))) : null
    return `${s.name}：${s.summary || s.subtitle || ''}${min ? ` 价格 ¥${min.toLocaleString('zh-CN')} 起，支持在线购买。` : ''}`
  }),
})
</script>

<template>
  <NotFoundPage v-if="solution === null" />
  <template v-else>
    <PageBanner
      :title="solution?.name || '解决方案'"
      :subtitle="solution?.subtitle || ''"
      :parent="{ label: '解决方案', to: '/solutions' }"
      :line="line.no ? line : null"
    />
    <StateBlock :loading="loading && !solution" :error="!solution ? loadError : ''" @retry="load(true)">
      <article v-if="solution" class="detail" :style="{ '--lc': line.color }">
        <div class="head">
          <ImageGallery :images="solution.gallery.length ? solution.gallery : [solution.mainImage]" :alt="solution.name" />

          <section id="buy" class="buybox" aria-labelledby="buy-title">
            <h2 id="buy-title" class="title">购买{{ solution.name }}</h2>
            <p class="tag">{{ solution.categoryName }} · {{ solution.deliveryLabel }}</p>

            <div class="price-row" aria-live="polite">
              <PriceTag v-if="version" size="lg" :price="version.price" :original-price="version.originalPrice" :unit="version.unit" />
            </div>

            <div class="opt">
              <p class="opt-label" id="ver-label">版本</p>
              <div class="versions" role="radiogroup" aria-labelledby="ver-label">
                <button
                  v-for="v in solution.versions"
                  :key="v.id"
                  type="button"
                  role="radio"
                  :aria-checked="v.id === versionId"
                  :class="{ on: v.id === versionId }"
                  @click="versionId = v.id"
                >
                  <span class="v-name">{{ v.name }}</span>
                  <small>{{ v.billingLabel }}</small>
                </button>
              </div>
              <p v-if="version?.description" class="vdesc">{{ version.description }}</p>
            </div>

            <div class="opt qty-row">
              <p class="opt-label">{{ version?.billingType === 'YEARLY' ? '订阅年限' : '购买数量' }}</p>
              <span class="qty-wrap">
                <QtyInput v-model="quantity" :label="version?.billingType === 'YEARLY' ? '订阅年限' : '购买数量'" />
                <span class="unit">{{ version?.unit }}</span>
              </span>
            </div>

            <div v-if="solution.services.length" class="opt">
              <p class="opt-label">增值服务</p>
              <ul class="services">
                <li v-for="sv in solution.services" :key="sv.id" :class="{ on: picked[sv.id] > 0 }">
                  <label>
                    <input type="checkbox" class="check" :checked="picked[sv.id] > 0" @change="toggleService(sv.id, $event.target.checked)" />
                    <span class="sv-name">{{ sv.name }}</span>
                    <PriceTag size="sm" :price="sv.price" :unit="sv.unit" />
                  </label>
                  <p v-if="sv.description" class="sv-desc">{{ sv.description }}</p>
                  <QtyInput
                    v-if="picked[sv.id] > 0"
                    class="sv-qty"
                    :model-value="picked[sv.id]"
                    :label="`${sv.name}数量`"
                    @update:model-value="setServiceQty(sv.id, $event)"
                  />
                </li>
              </ul>
            </div>

            <div class="total">
              <span>合计</span>
              <strong class="money">¥{{ formatCents(totalCents) }}</strong>
            </div>
            <div v-if="site.shopEnabled" class="actions">
              <button type="button" class="btn buy" :disabled="!version" @click="buy">立即购买</button>
              <a class="btn btn--ghost" :href="site.telHref">电话咨询</a>
            </div>
            <p v-if="site.shopEnabled" class="hint">无需注册即可下单，支持微信扫码支付；最终金额以订单确认页为准。</p>
            <template v-else>
              <div class="actions">
                <a class="btn" :href="site.telHref">电话咨询 <span class="num">{{ site.servicePhone }}</span></a>
              </div>
              <p class="hint">在线购买暂未开放，请电话咨询下单；以上为公示价格。</p>
            </template>
          </section>
        </div>

        <dl class="service-info" aria-label="交付与服务说明">
          <div><dt>交付方式</dt><dd>{{ solution.deliveryLabel }}</dd></div>
          <div><dt>售后支持</dt><dd>{{ solution.afterSales || '—' }}</dd></div>
          <div><dt>服务期限</dt><dd>{{ solution.servicePeriod || '—' }}</dd></div>
        </dl>

        <section class="block" aria-labelledby="detail-title">
          <h2 id="detail-title" class="block-title display">方案详情</h2>
          <!-- 富文本由后端白名单清洗后保存 -->
          <div class="rich" v-html="solution.content" />
        </section>

        <p class="links">
          购买即表示同意 <RouterLink to="/agreement/purchase" class="text-link">《产品购买服务协议》</RouterLink>，
          全部价格见 <RouterLink to="/price" class="text-link">价格公示</RouterLink>。
        </p>
      </article>
    </StateBlock>
  </template>
</template>

<style scoped>
.detail { max-width: var(--wide-w); margin: 0 auto; padding: 0 var(--gutter) 96px; }
.head { display: grid; grid-template-columns: minmax(0, 7fr) minmax(0, 5fr); gap: 48px; align-items: start; }

/* 购买面板：顶边是这条线路的颜色 */
.buybox {
  scroll-margin-top: calc(var(--header-h) + 16px);
  padding: 24px 28px 28px;
  background: var(--c-surface);
  border: 1.5px solid var(--c-ink);
  border-top: var(--stroke-trunk) solid var(--lc);
}
.title { font-size: 20px; line-height: 1.4; }
.tag { margin-top: 4px; font-size: 14px; color: var(--c-text-2); }
.price-row { margin-top: 16px; padding-bottom: 20px; border-bottom: 1px solid var(--c-line); }
.opt { margin-top: 20px; }
.opt-label { margin-bottom: 10px; font-size: 14px; font-weight: 700; color: var(--c-ink); }
.versions { display: flex; flex-wrap: wrap; gap: 8px; }
.versions button {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  min-width: 120px;
  padding: 8px 14px;
  text-align: left;
  background: var(--c-surface);
  border: 1.5px solid #c3c5bf;
  border-radius: var(--radius-sm);
  transition: border-color 0.15s, background-color 0.15s, color 0.15s;
}
.versions button:hover { border-color: var(--c-ink); }
.v-name { font-size: 15px; font-weight: 600; }
.versions small { font-size: 13px; color: var(--c-text-2); }
.versions button.on { color: var(--c-on-ink); background: var(--c-ink); border-color: var(--c-ink); }
.versions button.on small { color: var(--c-on-ink-2); }
.vdesc { margin-top: 10px; font-size: 14px; line-height: 1.7; color: var(--c-text-2); }
.qty-row { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
.qty-row .opt-label { margin: 0; }
.qty-wrap { display: inline-flex; align-items: center; gap: 10px; }
.unit { font-size: 15px; color: var(--c-text-2); }
.services li { padding: 12px 0; border-top: 1px solid var(--c-line); }
.services label { display: flex; align-items: center; flex-wrap: wrap; gap: 8px 10px; cursor: pointer; }
.sv-name { flex: 1; min-width: 8em; font-size: 15px; font-weight: 600; }
.sv-desc { margin: 4px 0 0 28px; font-size: 13px; color: var(--c-text-2); }
.sv-qty { margin: 10px 0 0 28px; }
.total {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 10px;
  margin-top: 20px;
  padding-top: 16px;
  font-size: 16px;
  font-weight: 600;
  border-top: var(--stroke-rule) solid var(--c-ink);
}
.total strong { font-size: 32px; font-weight: 700; line-height: 1; }
.actions { display: flex; gap: 10px; margin-top: 18px; }
.actions .btn { flex: 1; min-height: 52px; font-size: 17px; }
.actions .btn--ghost { flex: none; }
.hint { margin-top: 12px; font-size: 13px; color: var(--c-text-3); }

.service-info {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
  margin-top: 56px;
  padding-top: 20px;
  border-top: var(--stroke-line) solid var(--c-ink);
}
.service-info dt { font-size: 14px; font-weight: 700; color: var(--c-ink); }
.service-info dd { margin: 6px 0 0; font-size: 15px; line-height: 1.8; color: var(--c-text-2); }

.block { margin-top: 64px; }
.block-title { padding-bottom: 12px; margin-bottom: 28px; font-size: var(--fs-2xl); border-bottom: var(--stroke-line) solid var(--c-ink); }
.rich { max-width: 860px; font-size: 17px; line-height: 1.9; color: var(--c-text); overflow-wrap: anywhere; }
.rich :deep(p) { margin-bottom: 14px; }
.rich :deep(h2), .rich :deep(h3) { margin: 32px 0 12px; font-size: 20px; color: var(--c-ink); }
.rich :deep(ol) { margin: 0 0 14px 1.4em; list-style: decimal; }
/* 无序列表画成这条线路上的一串站点 */
.rich :deep(ul) { margin: 0 0 20px; padding: 0; list-style: none; }
.rich :deep(ul li) { position: relative; padding: 4px 0 4px 36px; }
.rich :deep(ul li)::before { content: ''; position: absolute; left: 7px; top: 0; bottom: 0; width: 5px; background: var(--lc); }
.rich :deep(ul li:first-child)::before { top: 50%; }
.rich :deep(ul li:last-child)::before { bottom: 50%; }
.rich :deep(ul li:only-child)::before { display: none; }
.rich :deep(ul li)::after { content: ''; position: absolute; left: 0; top: 50%; width: 19px; height: 19px; margin-top: -9.5px; background: #fff; border: 4px solid var(--lc); border-radius: 50%; }
.rich :deep(img) { display: block; max-width: 100%; height: auto; margin: 16px 0; }
.rich :deep(table) { width: 100%; border-collapse: collapse; margin-bottom: 14px; font-size: 15px; }
.rich :deep(td), .rich :deep(th) { padding: 8px 12px; border: 1px solid var(--c-line); }
.links { margin-top: 48px; font-size: 14px; color: var(--c-text-2); }

@media (max-width: 1023px) {
  .head { grid-template-columns: 1fr; gap: 28px; }
}
@media (max-width: 767px) {
  .buybox { padding: 20px 18px 22px; }
  .service-info { grid-template-columns: 1fr; gap: 16px; margin-top: 40px; }
  .rich { font-size: 16px; }
  .block { margin-top: 48px; }
}
</style>
