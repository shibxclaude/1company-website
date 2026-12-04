<script setup>
// 支付页：微信 Native 扫码。显示二维码、倒计时（以服务端时间为准）、轮询支付状态；
// 开发/演示环境（模拟支付）显示"模拟支付成功"按钮。
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { useRoute } from 'vue-router'
import { useHead } from '@unhead/vue'
import StateBlock from '../components/StateBlock.vue'
import { api } from '../api/http.js'
import { money } from '../utils/money.js'
import { resolveOrderToken, orderLink } from '../utils/orderTokens.js'

useHead({ title: '订单支付 - 北京一零科技有限公司', meta: [{ name: 'robots', content: 'noindex' }] })

const route = useRoute()
const orderNo = String(route.params.orderNo)
const token = resolveOrderToken(route, orderNo)

const order = ref(null)
const pay = ref(null)
const qr = ref('')
const status = ref('')
const loading = ref(true)
const error = ref('')
const remain = ref(0) // 剩余秒数
const mockPaying = ref(false)
let skew = 0 // 服务端时间 - 本地时间
let tick = null
let poll = null

const parseTime = (s) => new Date(s.replace(' ', 'T') + '+08:00').getTime()
const mmss = computed(() => `${String(Math.floor(remain.value / 60)).padStart(2, '0')}:${String(remain.value % 60).padStart(2, '0')}`)
const detailLink = computed(() => orderLink(`/user/orders/${orderNo}`, token))

function startCountdown(expireAt, serverTime) {
  skew = parseTime(serverTime) - Date.now()
  const end = parseTime(expireAt)
  const update = () => {
    remain.value = Math.max(0, Math.floor((end - (Date.now() + skew)) / 1000))
    if (remain.value === 0) checkStatus()
  }
  update()
  tick = setInterval(update, 1000)
}

async function checkStatus() {
  try {
    const s = await api.orderStatus(orderNo, token)
    status.value = s.status
    if (s.status !== 'PENDING_PAY') stop()
  } catch { /* 网络抖动时下次再查 */ }
}

function stop() {
  clearInterval(tick)
  clearInterval(poll)
}

async function load() {
  loading.value = true
  error.value = ''
  try {
    order.value = await api.order(orderNo, token)
    status.value = order.value.status
    if (status.value === 'PENDING_PAY') {
      pay.value = await api.pay(orderNo, token)
      const QRCode = (await import('qrcode')).default
      qr.value = await QRCode.toDataURL(pay.value.codeUrl, { width: 240, margin: 1, errorCorrectionLevel: 'M' })
      startCountdown(pay.value.payExpireAt, pay.value.serverTime)
      poll = setInterval(checkStatus, 3000)
    }
  } catch (e) {
    error.value = e.status === 404 ? '订单不存在，或您没有查看该订单的权限（请使用下单时的浏览器，或登录下单手机号对应的账号）' : e.message
    if (e.status === 409) await checkStatus()
  } finally {
    loading.value = false
  }
}

async function mockSucceed() {
  mockPaying.value = true
  try {
    await api.mockPay(orderNo, token)
    await checkStatus()
  } catch (e) {
    error.value = e.message
  } finally {
    mockPaying.value = false
  }
}

onMounted(load)
onBeforeUnmount(stop)
</script>

<template>
  <div class="page">
    <ol class="progress" aria-label="购买进度">
      <li class="done">选择方案</li>
      <li class="done">确认订单</li>
      <li :class="['PAID', 'IN_SERVICE', 'COMPLETED'].includes(status) ? 'done' : 'here'" aria-current="step">扫码支付</li>
    </ol>
    <StateBlock :loading="loading" :error="error && !order ? error : ''" @retry="load">
      <div v-if="order" class="panel">
        <header class="head">
          <div>
            <p class="label">订单号</p>
            <p class="no">{{ orderNo }}</p>
          </div>
          <div class="amount">
            <p class="label">应付金额</p>
            <p class="money big">{{ money(order.totalAmount) }}</p>
          </div>
        </header>
        <p class="sol">{{ order.solutionName }}<span v-for="i in order.items" :key="i.itemName">　{{ i.itemName }} × {{ i.quantity }}{{ i.unit }}</span></p>

        <!-- 待支付 -->
        <section v-if="status === 'PENDING_PAY' && pay" class="paybox" aria-live="polite">
          <template v-if="remain > 0">
            <p class="countdown">请在 <strong class="num">{{ mmss }}</strong> 内完成支付，超时订单将自动关闭</p>
            <div class="qr">
              <img v-if="qr" :src="qr" alt="微信支付二维码" width="240" height="240" />
            </div>
            <p class="scan">
              <svg class="wx" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 4C5 4 2 6.6 2 9.8c0 1.8 1 3.4 2.6 4.5L4 16.5l2.5-1.3c.8.2 1.6.3 2.5.3h.4a5.4 5.4 0 01-.2-1.5C9.2 10.9 12.2 8.5 16 8.5h.4C15.7 5.9 12.7 4 9 4zm6.9 5.8c-3.2 0-5.8 2.1-5.8 4.7s2.6 4.7 5.8 4.7c.7 0 1.3-.1 1.9-.3l2 1.1-.5-1.8c1.4-.9 2.4-2.2 2.4-3.7 0-2.6-2.6-4.7-5.8-4.7z" /></svg>
              请使用微信扫一扫完成支付
            </p>
            <p class="waiting">支付完成后页面将自动跳转…</p>
            <div v-if="pay.mock" class="mock">
              <p>当前为<strong>模拟支付模式</strong>（开发/演示环境，未接入真实微信支付）</p>
              <button type="button" class="btn btn--sm" :disabled="mockPaying" @click="mockSucceed">{{ mockPaying ? '处理中…' : '模拟支付成功' }}</button>
            </div>
          </template>
          <p v-else class="closed">支付已超时，订单正在关闭…</p>
        </section>

        <!-- 已支付 -->
        <section v-else-if="['PAID', 'IN_SERVICE', 'COMPLETED'].includes(status)" class="result ok" role="status">
          <span class="icon" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5" /></svg></span>
          <h1 class="display">支付成功</h1>
          <p>我们已通过短信和邮件向 {{ order.contactPhone }} / {{ order.contactEmail }} 发送订单确认，工作人员将在 1 个工作日内与您联系安排交付。</p>
          <div class="btns">
            <RouterLink :to="detailLink" class="btn">查看订单详情</RouterLink>
            <RouterLink to="/user/orders" class="btn btn--ghost">进入用户中心</RouterLink>
          </div>
        </section>

        <!-- 已退款 -->
        <section v-else-if="status === 'REFUNDED'" class="result" role="status">
          <span class="icon gray" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M12 6v8M12 17.5v.5" /></svg></span>
          <h1 class="display">订单已退款</h1>
          <p>款项已原路退回您的支付账户，一般 1-3 个工作日到账。</p>
          <div class="btns">
            <RouterLink :to="detailLink" class="btn">查看订单详情</RouterLink>
          </div>
        </section>

        <!-- 已关闭 -->
        <section v-else-if="status === 'CANCELLED'" class="result" role="status">
          <span class="icon gray" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M12 6v8M12 17.5v.5" /></svg></span>
          <h1 class="display">订单已关闭</h1>
          <p>{{ order.cancelReason || '订单已取消' }}。如需购买请重新下单。</p>
          <div class="btns">
            <RouterLink :to="order.solutionSlug ? `/solutions/${order.solutionSlug}#buy` : '/solutions'" class="btn">重新下单</RouterLink>
          </div>
        </section>
        <p v-if="error && order" class="err alert" role="alert">{{ error }}</p>
      </div>
    </StateBlock>
  </div>
</template>

<style scoped>
.page { max-width: 760px; margin: 0 auto; padding: 40px var(--gutter) 96px; }
.progress { position: relative; display: flex; margin-bottom: 32px; }
.progress::before { content: ''; position: absolute; left: 10px; right: 10px; top: 8px; height: 5px; background: var(--c-ink); }
.progress li { position: relative; z-index: 1; display: flex; flex: 1; flex-direction: column; align-items: center; gap: 8px; font-size: 14px; font-weight: 600; color: var(--c-ink); }
.progress li:first-child { align-items: flex-start; }
.progress li:last-child { align-items: flex-end; }
.progress li::before { content: ''; width: 21px; height: 21px; background: #fff; border: 4px solid var(--c-ink); border-radius: 50%; }
.progress li.here::before { background: var(--c-ink); box-shadow: 0 0 0 3px var(--c-paper), 0 0 0 5px var(--c-ink); }
.progress li.done:last-child::before { background: var(--c-ok); border-color: var(--c-ok); }

.panel { padding: 28px 32px 32px; background: var(--c-surface); border: 1.5px solid var(--c-ink); border-top-width: var(--stroke-trunk); }
.head { display: flex; justify-content: space-between; gap: 16px; flex-wrap: wrap; }
.label { font-size: 13px; color: var(--c-text-2); }
.no { margin-top: 4px; font-size: 20px; font-weight: 600; letter-spacing: 0.04em; }
.amount { text-align: right; }
.big { margin-top: 2px; font-size: 36px; font-weight: 700; line-height: 1.1; }
.sol { margin-top: 14px; padding-bottom: 18px; font-size: 15px; color: var(--c-text-2); border-bottom: 1px solid var(--c-line); }
.paybox { padding-top: 24px; text-align: center; }
.countdown { font-size: 16px; color: var(--c-text-2); }
.countdown strong { font-size: 26px; font-weight: 700; color: var(--c-ink); }
.qr { display: inline-block; margin: 20px 0 12px; padding: 12px; background: #fff; border: 1.5px solid var(--c-ink); }
.qr img { display: block; width: 240px; height: 240px; }
.scan { display: flex; align-items: center; justify-content: center; gap: 8px; font-size: 16px; font-weight: 600; }
.wx { width: 24px; height: 24px; fill: #07c160; }
.waiting { margin-top: 6px; font-size: 14px; color: var(--c-text-3); }
.mock { display: flex; flex-direction: column; align-items: center; gap: 10px; margin-top: 24px; padding: 14px; font-size: 14px; color: var(--c-warn); border: 1.5px dashed currentColor; }
.closed { padding: 40px 0; color: var(--c-text-2); }
.result { padding: 32px 0 8px; text-align: center; }
.result .icon { display: inline-flex; align-items: center; justify-content: center; width: 64px; height: 64px; background: var(--c-ok); border-radius: 50%; }
.result .icon svg { width: 32px; height: 32px; fill: none; stroke: #fff; stroke-width: 3; stroke-linecap: round; stroke-linejoin: round; }
.result .icon.gray { background: var(--c-text-3); }
.result h1 { margin-top: 16px; font-size: var(--fs-2xl); }
.result p { margin: 12px auto 0; max-width: 520px; font-size: 15px; line-height: 1.8; color: var(--c-text-2); }
.btns { display: flex; justify-content: center; gap: 12px; margin-top: 24px; flex-wrap: wrap; }
.err { margin-top: 16px; }
@media (max-width: 599px) {
  .page { padding-top: 28px; }
  .panel { padding: 20px 16px 24px; }
  .amount { text-align: left; }
}
</style>
