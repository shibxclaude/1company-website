<script setup>
// 订单详情：明细、状态与服务进度、联系人、电子协议。登录用户或持有订单凭证的游客可查看。
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useHead } from '@unhead/vue'
import StateBlock from '../components/StateBlock.vue'
import { api } from '../api/http.js'
import { money } from '../utils/money.js'
import { resolveOrderToken, orderLink } from '../utils/orderTokens.js'

useHead({ title: '订单详情 - 北京一零科技有限公司', meta: [{ name: 'robots', content: 'noindex' }] })

const route = useRoute()
const orderNo = String(route.params.orderNo)
const token = resolveOrderToken(route, orderNo)

const order = ref(null)
const loading = ref(true)
const error = ref('')
const cancelling = ref(false)

const STEPS = [
  ['PENDING_PAY', '提交订单'],
  ['PAID', '支付成功'],
  ['IN_SERVICE', '服务进行中'],
  ['COMPLETED', '已完成'],
]
const stepIndex = computed(() => STEPS.findIndex(([s]) => s === order.value?.status))
const payLink = computed(() => orderLink(`/pay/${orderNo}`, token))

async function load() {
  loading.value = true
  error.value = ''
  try {
    order.value = await api.order(orderNo, token)
  } catch (e) {
    error.value = e.status === 404 ? '订单不存在，或您没有查看该订单的权限。请登录下单手机号对应的账号后查看。' : e.message
  } finally {
    loading.value = false
  }
}

async function cancel() {
  if (!window.confirm('确定取消该订单吗？')) return
  cancelling.value = true
  try {
    await api.cancelOrder(orderNo, token)
    await load()
  } catch (e) {
    window.alert(e.message)
  } finally {
    cancelling.value = false
  }
}

onMounted(load)
</script>

<template>
  <div class="page">
    <p class="back"><RouterLink to="/user/orders" class="text-link">返回我的订单</RouterLink></p>
    <StateBlock :loading="loading" :error="error" @retry="load">
      <template v-if="order">
        <section class="panel head-panel">
          <div class="head">
            <div>
              <h1 class="display">{{ order.statusLabel }}</h1>
              <p class="no-line">订单号 <span class="no">{{ order.orderNo }}</span>　下单时间 <time>{{ order.createdAt }}</time></p>
            </div>
            <div class="ops">
              <template v-if="order.status === 'PENDING_PAY'">
                <RouterLink :to="payLink" class="btn">去支付</RouterLink>
                <button type="button" class="btn btn--ghost cancel" :disabled="cancelling" @click="cancel">{{ cancelling ? '取消中…' : '取消订单' }}</button>
              </template>
            </div>
          </div>
          <p v-if="order.status === 'CANCELLED'" class="cancelled">订单已取消：{{ order.cancelReason }}（<time>{{ order.cancelledAt }}</time>）</p>
          <p v-else-if="order.status === 'REFUNDED'" class="cancelled">订单已全额退款 {{ money(order.refundedAmount) }}，款项已原路退回您的支付账户，一般 1-3 个工作日到账。</p>
          <!-- 订单进度：四站线路，已到达的站点涂实 -->
          <ol v-else class="steps">
            <li v-for="([s, l], i) in STEPS" :key="s" :class="{ done: i <= stepIndex, here: i === stepIndex }">{{ l }}</li>
          </ol>
        </section>

        <section class="panel">
          <h2>订单明细</h2>
          <p class="sol">
            <RouterLink v-if="order.solutionSlug" :to="`/solutions/${order.solutionSlug}`">{{ order.solutionName }}</RouterLink>
            <span v-else>{{ order.solutionName }}</span>
          </p>
          <div class="table-wrap">
            <table class="table">
              <thead><tr><th scope="col">项目</th><th scope="col" class="r">单价</th><th scope="col" class="r">数量</th><th scope="col" class="r">小计</th></tr></thead>
              <tbody>
                <tr v-for="i in order.items" :key="i.itemName">
                  <td>{{ i.itemName }}<small>{{ i.itemType === 'VERSION' ? '版本' : '增值服务' }}</small></td>
                  <td class="r money">{{ money(i.unitPrice) }}/{{ i.unit }}</td>
                  <td class="r num">{{ i.quantity }}</td>
                  <td class="r money">{{ money(i.amount) }}</td>
                </tr>
              </tbody>
            </table>
          </div>
          <p class="total">
            订单金额 <strong class="money">{{ money(order.totalAmount) }}</strong>
            <span v-if="Number(order.refundedAmount) > 0" class="refunded">（已退款 {{ money(order.refundedAmount) }}）</span>
          </p>
          <p v-if="order.paidAt" class="paid">支付时间 <time>{{ order.paidAt }}</time>　支付方式 {{ order.payChannel === 'MOCK' ? '模拟支付' : '微信支付' }}</p>
        </section>

        <section class="panel">
          <h2>服务进度</h2>
          <ul class="logs">
            <li v-for="(l, i) in [...order.logs].reverse()" :key="i">
              <time>{{ l.createdAt }}</time>
              <strong>{{ l.toStatusLabel }}</strong>
              <span v-if="l.note">{{ l.note }}</span>
            </li>
          </ul>
        </section>

        <section class="panel two">
          <div>
            <h2>联系人</h2>
            <p>{{ order.contactName }}　<span class="num">{{ order.contactPhone }}</span></p>
            <p>{{ order.contactEmail }}</p>
            <p v-if="order.companyName">{{ order.companyName }}</p>
            <p v-if="order.remark" class="remark">备注：{{ order.remark }}</p>
          </div>
          <div>
            <h2>电子协议</h2>
            <p><RouterLink to="/agreement/purchase" target="_blank" class="text-link">《产品购买服务协议》</RouterLink>（{{ order.agreementVersion }}，下单时已同意）</p>
            <p><RouterLink to="/agreement/privacy" target="_blank" class="text-link">《隐私政策》</RouterLink></p>
          </div>
        </section>
      </template>
    </StateBlock>
  </div>
</template>

<style scoped>
.page { max-width: 1000px; margin: 0 auto; padding: 32px var(--gutter) 96px; }
.back { margin-bottom: 20px; font-size: 15px; }
.panel { margin-bottom: 20px; padding: 24px 28px; background: var(--c-surface); border: 1.5px solid var(--c-ink); }
.head-panel { border-top-width: var(--stroke-trunk); }
.panel h2 { margin-bottom: 14px; font-size: 18px; }
.head { display: flex; justify-content: space-between; gap: 16px; flex-wrap: wrap; }
.head h1 { font-size: var(--fs-2xl); }
.no-line { margin-top: 8px; font-size: 14px; color: var(--c-text-2); }
.no { font-weight: 600; color: var(--c-ink); }
.ops { display: flex; gap: 10px; align-items: center; }
.steps { position: relative; display: flex; margin-top: 28px; }
.steps::before { content: ''; position: absolute; left: 10px; right: 10px; top: 8px; height: 5px; background: #c9cbc5; }
.steps li { position: relative; z-index: 1; display: flex; flex: 1; flex-direction: column; align-items: center; gap: 8px; font-size: 14px; color: var(--c-text-3); }
.steps li:first-child { align-items: flex-start; }
.steps li:last-child { align-items: flex-end; }
.steps li::before { content: ''; width: 21px; height: 21px; background: #fff; border: 4px solid #c9cbc5; border-radius: 50%; }
.steps li.done { color: var(--c-ink); font-weight: 600; }
.steps li.done::before { border-color: var(--c-ink); }
.steps li.here::before { background: var(--c-ink); box-shadow: 0 0 0 3px var(--c-surface), 0 0 0 5px var(--c-ink); }
/* 已到达的路段涂成墨线 */
.steps li.done:not(:first-child)::after { content: ''; position: absolute; top: 8px; right: 50%; width: 100%; height: 5px; background: var(--c-ink); z-index: -1; }
.steps li.done:last-child::after { right: 10px; }
.cancelled { margin-top: 14px; font-size: 15px; color: var(--c-text-2); }
.sol { margin-bottom: 12px; font-size: 17px; font-weight: 700; }
.sol a { text-decoration: underline; text-underline-offset: 4px; }
.table-wrap { border-top-width: var(--stroke-rule); }
td small { margin-left: 8px; font-size: 13px; color: var(--c-text-2); }
.total { display: flex; align-items: baseline; justify-content: flex-end; flex-wrap: wrap; gap: 4px 12px; margin-top: 16px; font-size: 15px; font-weight: 600; }
.total strong { font-size: 26px; }
.paid { margin-top: 6px; text-align: right; font-size: 14px; color: var(--c-text-2); }
.logs li { display: grid; grid-template-columns: 170px 110px 1fr; gap: 8px; padding: 10px 0; font-size: 15px; border-bottom: 1px solid var(--c-line); }
.logs time { color: var(--c-text-2); }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }
.two p { font-size: 15px; line-height: 1.9; color: var(--c-text); }
.remark { color: var(--c-text-2) !important; }
.refunded { font-size: 14px; color: var(--c-danger); }
@media (max-width: 599px) {
  .panel { padding: 18px 16px; }
  .logs li { grid-template-columns: 1fr; gap: 2px; }
  .two { grid-template-columns: 1fr; }
  .steps li { font-size: 13px; }
}
</style>
