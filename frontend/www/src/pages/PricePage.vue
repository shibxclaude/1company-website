<script setup>
// 价格公示：全部在售解决方案的版本价格、计费方式、增值服务价目。无需登录。
import { onMounted, onServerPrefetch } from 'vue'
import PageBanner from '../components/PageBanner.vue'
import StateBlock from '../components/StateBlock.vue'
import { useSeo } from '../composables/useSeo.js'
import { useCatalogStore } from '../stores/catalog.js'
import { money } from '../utils/money.js'
import { company } from '../data/site.js'
import { useSiteStore } from '../stores/site.js'
import LineBadge from '../components/LineBadge.vue'
import { lineBySlug, lineOf } from '../utils/lines.js'

const site = useSiteStore()

const catalog = useCatalogStore()
onServerPrefetch(() => catalog.loadPrice())
onMounted(() => catalog.loadPrice({ force: true }))

const unitText = (u) => (u ? `/${u}` : '')
// 线路编号与首页、解决方案页一致；方案列表还没取到时按价格表顺序编号
const lineFor = (s, i) => (catalog.solutions.length ? lineBySlug(catalog.solutions, s.slug) : lineOf(i))

useSeo({
  title: '价格公示',
  description: '一零科技全部解决方案价格公示：各版本价格、计费方式（一次性买断/按年订阅）与增值服务（运维、部署、培训）价目，公开透明。',
})
</script>

<template>
  <PageBanner title="价格公示" subtitle="全部在售解决方案的公开价格（人民币，含税）。无需注册即可在线下单，通过微信扫码支付。" :parent="{ label: '产品中心', to: '/products' }" />
  <section class="price-section">
    <StateBlock
      :loading="!catalog.price && !catalog.error"
      :error="!catalog.price ? catalog.error || '' : ''"
      :empty="!!catalog.price && !catalog.price.solutions.length"
      empty-text="暂无在售解决方案"
      @retry="catalog.loadPrice({ force: true })"
    >
      <div v-if="catalog.price" class="wrap">
        <p class="updated">价格更新时间 <time>{{ catalog.price.generatedAt }}</time></p>

        <h2 class="h display">一、解决方案价格</h2>
        <!-- 窄屏：每个方案一组，版本逐行列出，价格右对齐 -->
        <ul class="m-list" aria-label="解决方案价格">
          <li v-for="(s, si) in catalog.price.solutions" :key="s.id" class="m-sol">
            <div class="m-head">
              <LineBadge :line="lineFor(s, si)" />
              <div>
                <h3>{{ s.name }}</h3>
                <p>{{ s.categoryName }} · {{ s.deliveryLabel }}</p>
              </div>
            </div>
            <dl class="m-vers">
              <div v-for="v in s.versions" :key="v.id" class="m-ver">
                <dt>{{ v.name }}<small>{{ v.billingLabel }}<template v-if="v.description"> · {{ v.description }}</template></small></dt>
                <dd>
                  <strong class="money">{{ money(v.price) }}</strong><span class="u">{{ unitText(v.unit) }}</span>
                  <del v-if="v.originalPrice" class="money">{{ money(v.originalPrice) }}</del>
                </dd>
              </div>
            </dl>
            <RouterLink :to="`/solutions/${s.slug}#buy`" class="btn btn--sm btn--block">{{ site.shopEnabled ? '购买' : '咨询' }}{{ s.name }}</RouterLink>
          </li>
        </ul>
        <div class="table-wrap t-versions">
          <table class="table">
            <thead>
              <tr><th scope="col">解决方案</th><th scope="col">版本</th><th scope="col">计费方式</th><th scope="col" class="r">价格</th><th scope="col">版本说明</th><th scope="col">交付方式</th><th scope="col"><span class="sr-only">操作</span></th></tr>
            </thead>
            <tbody>
              <template v-for="(s, si) in catalog.price.solutions" :key="s.id">
                <tr v-for="(v, i) in s.versions" :key="v.id" :class="{ first: i === 0 }">
                  <th v-if="i === 0" :rowspan="s.versions.length" scope="row" class="sol">
                    <span class="sol-in">
                      <LineBadge :line="lineFor(s, si)" />
                      <span class="sol-name">{{ s.name }}<small>{{ s.categoryName }}</small></span>
                    </span>
                  </th>
                  <td class="ver">{{ v.name }}</td>
                  <td class="nowrap">{{ v.billingLabel }}</td>
                  <td class="r price">
                    <strong class="money">{{ money(v.price) }}</strong><span class="u">{{ unitText(v.unit) }}</span>
                    <del v-if="v.originalPrice" class="money">{{ money(v.originalPrice) }}</del>
                  </td>
                  <td class="desc">{{ v.description || '—' }}</td>
                  <td v-if="i === 0" :rowspan="s.versions.length" class="deliv">{{ s.deliveryLabel }}</td>
                  <td v-if="i === 0" :rowspan="s.versions.length"><RouterLink :to="`/solutions/${s.slug}#buy`" class="btn btn--sm buy">{{ site.shopEnabled ? '购买' : '咨询' }}</RouterLink></td>
                </tr>
              </template>
            </tbody>
          </table>
        </div>

        <h2 class="h display">二、增值服务价目</h2>
        <ul class="m-list" aria-label="增值服务价目">
          <li v-for="(s, si) in catalog.price.solutions" :key="s.id" class="m-sol">
            <div class="m-head">
              <LineBadge :line="lineFor(s, si)" />
              <div><h3>{{ s.name }}</h3></div>
            </div>
            <dl class="m-vers">
              <div v-for="sv in s.services" :key="sv.id" class="m-ver">
                <dt>{{ sv.name }}<small v-if="sv.description">{{ sv.description }}</small></dt>
                <dd><strong class="money">{{ money(sv.price) }}</strong><span class="u">/{{ sv.unit }}</span></dd>
              </div>
            </dl>
          </li>
        </ul>
        <div class="table-wrap t-services">
          <table class="table">
            <thead>
              <tr><th scope="col">所属解决方案</th><th scope="col">增值服务</th><th scope="col" class="r">价格</th><th scope="col">说明</th></tr>
            </thead>
            <tbody>
              <template v-for="(s, si) in catalog.price.solutions" :key="s.id">
                <tr v-for="(sv, i) in s.services" :key="sv.id" :class="{ first: i === 0 }">
                  <th v-if="i === 0" :rowspan="s.services.length" scope="row" class="sol">
                    <span class="sol-in">
                      <LineBadge :line="lineFor(s, si)" />
                      <span class="sol-name">{{ s.name }}</span>
                    </span>
                  </th>
                  <td>{{ sv.name }}</td>
                  <td class="r price"><strong class="money">{{ money(sv.price) }}</strong><span class="u">/{{ sv.unit }}</span></td>
                  <td class="desc">{{ sv.description || '—' }}</td>
                </tr>
              </template>
            </tbody>
          </table>
        </div>

        <h2 class="h display">三、说明</h2>
        <ol class="notes">
          <li>以上价格均为人民币含税价。按年订阅的版本按"年"计价，购买时可选择订阅年限。</li>
          <li>服务期限：{{ catalog.price.solutions.map((s) => `${s.name}——${s.servicePeriod || '见方案详情'}`).join('；') }}。</li>
          <li>下单无需注册，支持微信扫码支付；订单提交后 30 分钟内未支付将自动关闭。</li>
          <li>交付、退款等事项见<RouterLink to="/agreement/purchase" class="text-link">《产品购买服务协议》</RouterLink>。如需定制或批量采购，请致电 <a :href="`tel:${company.phone}`" class="num tel">{{ company.phoneDisplay }}</a>。</li>
          <li>价格更新时间：<time>{{ catalog.price.generatedAt }}</time></li>
        </ol>
      </div>
    </StateBlock>
  </section>
</template>

<style scoped>
.price-section { padding-bottom: 96px; }
.wrap { max-width: var(--wide-w); margin: 0 auto; padding: 0 var(--gutter); }
.updated { margin-bottom: 8px; font-size: 14px; color: var(--c-text-2); }
.updated time { font-weight: 600; color: var(--c-ink); }
.h { margin: 56px 0 16px; font-size: var(--fs-xl); }
.wrap > .h:first-of-type { margin-top: 24px; }
.table { min-width: 860px; }
.table tbody tr.first > * { border-top: 1.5px solid var(--c-ink); }
.table tbody tr:first-child > * { border-top: 0; }
.sol { min-width: 220px; font-weight: 700; color: var(--c-ink); vertical-align: top !important; border-right: 1px solid var(--c-line); }
.sol-in { display: flex; align-items: flex-start; gap: 10px; }
.sol-name { padding-top: 1px; }
.sol small { display: block; margin-top: 4px; font-weight: 400; font-size: 13px; color: var(--c-text-2); }
.ver, .nowrap { white-space: nowrap; }
.ver { font-weight: 600; }
/* 价格列：固定两位小数、等宽数字、右对齐，小数点上下对齐 */
.price strong { font-size: 19px; font-weight: 700; color: var(--c-ink); }
.price .u { margin-left: 2px; font-size: 13px; color: var(--c-text-2); }
.price del { display: block; font-size: 13px; color: var(--c-text-3); }
.desc { min-width: 220px; font-size: 14px; color: var(--c-text-2); }
.deliv { font-size: 14px; vertical-align: top !important; }
.notes { margin-left: 1.4em; max-width: 60em; list-style: decimal; font-size: 15px; line-height: 2; color: var(--c-text-2); }
.tel { font-weight: 700; color: var(--c-ink); white-space: nowrap; }
.m-list { display: none; }
@media (max-width: 767px) {
  .h { margin-top: 44px; }
  .table-wrap { display: none; }
  .m-list { display: block; border-top: var(--stroke-rule) solid var(--c-ink); }
  .m-sol { padding: 18px 0 20px; border-bottom: 1.5px solid var(--c-ink); }
  .m-head { display: flex; align-items: flex-start; gap: 10px; }
  .m-head h3 { font-size: 17px; line-height: 1.4; }
  .m-head p { margin-top: 2px; font-size: 13px; color: var(--c-text-2); }
  .m-vers { margin: 12px 0 14px; }
  .m-ver { display: flex; justify-content: space-between; align-items: baseline; gap: 12px; padding: 10px 0; border-top: 1px solid var(--c-line); }
  .m-ver dt { min-width: 0; font-size: 15px; font-weight: 600; }
  .m-ver dt small { display: block; margin-top: 2px; font-size: 13px; font-weight: 400; color: var(--c-text-2); }
  .m-ver dd { margin: 0; text-align: right; white-space: nowrap; }
  .m-ver strong { font-size: 18px; font-weight: 700; }
  .m-ver .u { margin-left: 2px; font-size: 12px; color: var(--c-text-2); }
  .m-ver del { display: block; font-size: 12px; color: var(--c-text-3); }
}
</style>
