<script setup>
// 用户中心 - 我的订单：待支付 / 已支付 / 服务进行中 / 已完成 / 已取消
import { ref, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useHead } from '@unhead/vue'
import UserNav from '../components/UserNav.vue'
import StateBlock from '../components/StateBlock.vue'
import { api, getToken } from '../api/http.js'
import { useUserStore } from '../stores/user.js'
import { money } from '../utils/money.js'

useHead({ title: '我的订单 - 北京一零科技有限公司', meta: [{ name: 'robots', content: 'noindex' }] })

const route = useRoute()
const router = useRouter()
const user = useUserStore()
const TABS = [
  ['', '全部'],
  ['PENDING_PAY', '待支付'],
  ['PAID', '已支付'],
  ['IN_SERVICE', '服务进行中'],
  ['COMPLETED', '已完成'],
  ['CANCELLED', '已取消'],
  ['REFUNDED', '已退款'],
]
const status = ref(typeof route.query.status === 'string' ? route.query.status : '')
const list = ref([])
const total = ref(0)
const page = ref(1)
const loading = ref(false)
const error = ref('')

async function load(reset = true) {
  if (reset) page.value = 1
  loading.value = true
  error.value = ''
  try {
    const r = await api.myOrders({ status: status.value, page: page.value, size: 10 })
    list.value = reset ? r.list : [...list.value, ...r.list]
    total.value = r.total
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

function more() {
  page.value += 1
  load(false)
}

onMounted(() => {
  if (!getToken()) return router.replace({ path: '/user/login', query: { redirect: route.fullPath } })
  user.restore()
  load()
})
watch(status, (s) => {
  router.replace({ query: s ? { status: s } : {} })
  load()
})
</script>

<template>
  <div class="page">
    <UserNav />
    <div class="segments tabs" role="tablist" aria-label="订单状态">
      <button v-for="[v, l] in TABS" :key="v" type="button" role="tab" :aria-selected="status === v" @click="status = v">{{ l }}</button>
    </div>
    <StateBlock
      :loading="loading && !list.length"
      :error="!list.length ? error : ''"
      :empty="!loading && !list.length"
      :empty-text="status ? '该状态下暂无订单' : '您还没有订单'"
      @retry="load()"
    >
      <template #empty>
        <RouterLink v-if="!status" to="/solutions" class="btn btn--sm">浏览解决方案</RouterLink>
        <button v-else type="button" class="btn btn--ghost btn--sm" @click="status = ''">查看全部订单</button>
      </template>
      <ul class="list">
        <li v-for="o in list" :key="o.orderNo" class="order">
          <div class="top">
            <span><time>{{ o.createdAt }}</time>　订单号 <span class="no">{{ o.orderNo }}</span></span>
            <span class="st" :class="`st--${o.status}`">{{ o.statusLabel }}</span>
          </div>
          <div class="mid">
            <div class="info">
              <p class="name">{{ o.solutionName }}</p>
              <p class="sum">{{ o.itemSummary }}</p>
            </div>
            <div class="right">
              <p class="money amt">{{ money(o.totalAmount) }}</p>
              <div class="btns">
                <RouterLink v-if="o.status === 'PENDING_PAY'" :to="`/pay/${o.orderNo}`" class="btn btn--sm">去支付</RouterLink>
                <RouterLink :to="`/user/orders/${o.orderNo}`" class="btn btn--ghost btn--sm">订单详情</RouterLink>
              </div>
            </div>
          </div>
        </li>
      </ul>
      <p v-if="list.length < total" class="more"><button type="button" class="btn btn--ghost" :disabled="loading" @click="more">{{ loading ? '加载中…' : '加载更多' }}</button></p>
    </StateBlock>
  </div>
</template>

<style scoped>
.page { max-width: 1000px; margin: 0 auto; padding: 40px var(--gutter) 96px; }
.tabs { margin-bottom: 24px; }
.order { margin-bottom: 16px; background: var(--c-surface); border: 1.5px solid var(--c-ink); }
.top { display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; padding: 10px 20px; font-size: 14px; color: var(--c-text-2); border-bottom: 1px solid var(--c-line); }
.top .no { color: var(--c-ink); font-weight: 600; }
/* 订单状态：文字 + 色块，不只靠颜色 */
.st { padding: 0 8px; font-size: 13px; font-weight: 700; line-height: 24px; color: #fff; background: var(--c-text-3); border-radius: var(--radius-sm); }
.st--PENDING_PAY { color: var(--c-ink); background: var(--line-3); }
.st--PAID, .st--IN_SERVICE { background: var(--line-1); }
.st--COMPLETED { background: var(--c-ok); }
.mid { display: flex; justify-content: space-between; align-items: center; gap: 16px; flex-wrap: wrap; padding: 18px 20px; }
.info { min-width: 0; }
.name { font-size: 17px; font-weight: 700; }
.sum { margin-top: 6px; font-size: 14px; color: var(--c-text-2); }
.right { text-align: right; }
.amt { font-size: 24px; font-weight: 700; }
.btns { display: flex; gap: 8px; justify-content: flex-end; margin-top: 10px; }
.more { margin-top: 24px; text-align: center; }
@media (max-width: 599px) { .right { text-align: left; } .btns { justify-content: flex-start; } .top, .mid { padding-left: 14px; padding-right: 14px; } }
</style>
