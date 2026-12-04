<script setup>
// 下单确认：已选方案/版本/数量/增值服务与金额汇总 + 联系人表单。游客可直接提交，无需注册。
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useHead } from '@unhead/vue'
import StateBlock from '../components/StateBlock.vue'
import QtyInput from '../components/QtyInput.vue'
import { useCatalogStore } from '../stores/catalog.js'
import { useUserStore } from '../stores/user.js'
import { api } from '../api/http.js'
import { estimateTotal, formatCents, money } from '../utils/money.js'
import { saveOrderToken, orderLink } from '../utils/orderTokens.js'

useHead({ title: '确认订单 - 北京一零科技有限公司', meta: [{ name: 'robots', content: 'noindex' }] })

const route = useRoute()
const router = useRouter()
const catalog = useCatalogStore()
const user = useUserStore()

const slug = String(route.query.slug || '')
const solution = computed(() => catalog.details[slug])
const loading = ref(true)
const loadError = ref('')

const versionId = ref(Number(route.query.v) || null)
const quantity = ref(Math.min(99, Math.max(1, Number(route.query.q) || 1)))
const serviceQty = ref(
  Object.fromEntries(
    String(route.query.s || '')
      .split(',')
      .filter(Boolean)
      .map((p) => p.split(':').map(Number))
      .filter(([id, n]) => id > 0 && n > 0)
      .map(([id, n]) => [id, Math.min(99, n)]),
  ),
)

const version = computed(() => solution.value?.versions.find((v) => v.id === versionId.value) || null)
const services = computed(() =>
  (solution.value?.services || []).filter((s) => serviceQty.value[s.id] > 0).map((s) => ({ ...s, quantity: serviceQty.value[s.id] })),
)
const totalCents = computed(() => estimateTotal(version.value, quantity.value, services.value))

const CONTACT_KEY = 'cn01_last_contact'
const form = reactive({ contactName: '', contactPhone: '', contactEmail: '', companyName: '', remark: '', agreed: false })
const errors = reactive({})
const submitting = ref(false)
const submitError = ref('')

onMounted(async () => {
  try {
    Object.assign(form, JSON.parse(localStorage.getItem(CONTACT_KEY) || '{}'), { agreed: false, remark: '' })
  } catch { /* ignore */ }
  if (!slug) {
    loadError.value = '缺少解决方案参数，请从解决方案页面选择后购买'
    loading.value = false
    return
  }
  try {
    await catalog.loadDetail(slug, { force: true })
    if (solution.value && !version.value) versionId.value = solution.value.versions[0]?.id ?? null
  } catch (e) {
    loadError.value = e.message
  } finally {
    loading.value = false
  }
})
watch(() => user.user, (u) => { if (u && !form.contactPhone) form.contactPhone = u.phone }, { immediate: true })

function validate() {
  Object.keys(errors).forEach((k) => delete errors[k])
  if (!form.contactName.trim()) errors.contactName = '请填写姓名'
  if (!/^1[3-9]\d{9}$/.test(form.contactPhone)) errors.contactPhone = '请填写正确的手机号'
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.contactEmail.trim())) errors.contactEmail = '请填写正确的邮箱'
  if (!form.agreed) errors.agreed = '请阅读并同意《产品购买服务协议》'
  return Object.keys(errors).length === 0
}

// 提交过一次出现错误后，用户每改一处就重新校验，改对的提示立即消失
watch(form, () => {
  if (Object.keys(errors).length) validate()
})

async function submit() {
  submitError.value = ''
  if (!validate() || !version.value) return
  submitting.value = true
  try {
    const body = {
      slug,
      versionId: version.value.id,
      quantity: quantity.value,
      services: services.value.map((s) => ({ serviceId: s.id, quantity: s.quantity })),
      contactName: form.contactName.trim(),
      contactPhone: form.contactPhone,
      contactEmail: form.contactEmail.trim(),
      companyName: form.companyName.trim() || undefined,
      remark: form.remark.trim() || undefined,
      agreed: form.agreed,
      // 页面上显示的应付金额：后台若在此期间改了价，服务端会拒绝，避免按用户没看到的价格下单
      expectedTotal: (totalCents.value / 100).toFixed(2),
    }
    const created = await api.createOrder(body)
    saveOrderToken(created.orderNo, created.accessToken)
    try {
      const { contactName, contactPhone, contactEmail, companyName } = body
      localStorage.setItem(CONTACT_KEY, JSON.stringify({ contactName, contactPhone, contactEmail, companyName: companyName || '' }))
    } catch { /* ignore */ }
    router.replace(orderLink(`/pay/${created.orderNo}`, created.accessToken))
  } catch (e) {
    submitError.value = e.message
    // 价格已更新（409）：重新拉取价格，页面显示新金额，用户确认后再提交
    if (e.status === 409) await catalog.loadDetail(slug, { force: true }).catch(() => {})
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <div class="page">
    <!-- 下单进度画成三站线路：选择方案 → 确认订单 → 扫码支付 -->
    <ol class="progress" aria-label="购买进度">
      <li class="done">选择方案</li>
      <li class="here" aria-current="step">确认订单</li>
      <li>扫码支付</li>
    </ol>
    <h1 class="page-title display">确认订单</h1>
    <StateBlock :loading="loading" :error="loadError || (solution === null ? '该解决方案已下架，请返回解决方案页重新选择' : '')" @retry="$router.go(0)">
      <div v-if="solution" class="layout">
        <section class="panel summary" aria-labelledby="sum-title">
          <h2 id="sum-title">订单内容</h2>
          <div class="sol">
            <img :src="solution.mainImage" alt="" width="120" height="78" />
            <div>
              <RouterLink :to="`/solutions/${solution.slug}`" class="name">{{ solution.name }}</RouterLink>
              <p class="meta">交付方式：{{ solution.deliveryLabel }}<template v-if="solution.servicePeriod">　{{ solution.servicePeriod }}</template></p>
            </div>
          </div>
          <table class="items">
            <thead><tr><th scope="col">项目</th><th scope="col" class="num">单价</th><th scope="col" class="num">数量</th><th scope="col" class="num">小计</th></tr></thead>
            <tbody>
              <tr v-if="version">
                <td>
                  <select v-model="versionId" class="input" aria-label="版本">
                    <option v-for="v in solution.versions" :key="v.id" :value="v.id">{{ v.name }}（{{ v.billingLabel }}）</option>
                  </select>
                </td>
                <td class="num money">{{ money(version.price) }}/{{ version.unit }}</td>
                <td class="num"><QtyInput v-model="quantity" label="购买数量" /></td>
                <td class="num money">¥{{ formatCents(estimateTotal(version, quantity)) }}</td>
              </tr>
              <tr v-for="s in services" :key="s.id">
                <td>{{ s.name }}<small>增值服务</small></td>
                <td class="num money">{{ money(s.price) }}/{{ s.unit }}</td>
                <td class="num">
                  <QtyInput :model-value="s.quantity" :min="0" :label="`${s.name}数量`" @update:model-value="serviceQty = { ...serviceQty, [s.id]: $event }" />
                </td>
                <td class="num money">¥{{ formatCents(estimateTotal({ price: s.price }, s.quantity)) }}</td>
              </tr>
            </tbody>
          </table>
          <p class="total">应付金额 <strong class="money">¥{{ formatCents(totalCents) }}</strong></p>
          <p class="tip">如提交时价格已调整，系统会提示并显示新价格，请确认后再提交；订单提交后请在 30 分钟内完成支付。</p>
        </section>

        <form class="panel form" novalidate @submit.prevent="submit">
          <h2>联系人信息</h2>
          <p v-if="!user.loggedIn" class="guest">无需注册即可下单。<RouterLink :to="{ path: '/user/login', query: { redirect: $route.fullPath } }" class="text-link">登录</RouterLink>后可在用户中心统一管理订单。</p>
          <label class="field" :class="{ err: errors.contactName }">
            <span>姓名<i aria-hidden="true">*</i></span>
            <input v-model="form.contactName" class="input" maxlength="50" autocomplete="name" required :aria-invalid="!!errors.contactName" />
            <em v-if="errors.contactName" class="field-err">{{ errors.contactName }}</em>
          </label>
          <label class="field" :class="{ err: errors.contactPhone }">
            <span>手机号<i aria-hidden="true">*</i></span>
            <input v-model="form.contactPhone" class="input" type="tel" maxlength="11" inputmode="numeric" autocomplete="tel" required :aria-invalid="!!errors.contactPhone" />
            <em v-if="errors.contactPhone" class="field-err">{{ errors.contactPhone }}</em>
          </label>
          <label class="field" :class="{ err: errors.contactEmail }">
            <span>邮箱<i aria-hidden="true">*</i></span>
            <input v-model="form.contactEmail" class="input" type="email" maxlength="100" autocomplete="email" required :aria-invalid="!!errors.contactEmail" />
            <em v-if="errors.contactEmail" class="field-err">{{ errors.contactEmail }}</em>
          </label>
          <label class="field">
            <span>企业名称（选填）</span>
            <input v-model="form.companyName" class="input" maxlength="100" autocomplete="organization" />
          </label>
          <label class="field">
            <span>备注（选填）</span>
            <textarea v-model="form.remark" class="input" maxlength="500" rows="3" placeholder="如期望的部署时间、开票信息等" />
          </label>
          <label class="agree" :class="{ err: errors.agreed }">
            <input v-model="form.agreed" type="checkbox" class="check" />
            <span>我已阅读并同意 <RouterLink to="/agreement/purchase" target="_blank" class="text-link">《产品购买服务协议》</RouterLink> 和 <RouterLink to="/agreement/privacy" target="_blank" class="text-link">《隐私政策》</RouterLink></span>
          </label>
          <em v-if="errors.agreed" class="field-err agree-err">{{ errors.agreed }}</em>
          <p v-if="submitError" class="submit-err alert" role="alert">{{ submitError }}</p>
          <button type="submit" class="btn btn--block submit" :disabled="submitting || !version">
            {{ submitting ? '提交中…' : '提交订单' }}<span v-if="!submitting" class="num">¥{{ formatCents(totalCents) }}</span>
          </button>
        </form>
      </div>
    </StateBlock>
  </div>
</template>

<style scoped>
.page { max-width: var(--wide-w); margin: 0 auto; padding: 40px var(--gutter) 96px; }

.progress { position: relative; display: flex; max-width: 520px; margin-bottom: 36px; }
.progress::before { content: ''; position: absolute; left: 10px; right: 10px; top: 8px; height: 5px; background: #c9cbc5; }
.progress::after { content: ''; position: absolute; left: 10px; width: 50%; top: 8px; height: 5px; background: var(--c-ink); }
.progress li { position: relative; z-index: 1; display: flex; flex: 1; flex-direction: column; align-items: center; gap: 8px; font-size: 14px; color: var(--c-text-3); }
.progress li:first-child { align-items: flex-start; }
.progress li:last-child { align-items: flex-end; }
.progress li::before { content: ''; width: 21px; height: 21px; background: #fff; border: 4px solid #c9cbc5; border-radius: 50%; }
.progress li.done, .progress li.here { color: var(--c-ink); font-weight: 600; }
.progress li.done::before { border-color: var(--c-ink); }
.progress li.here::before { background: var(--c-ink); border-color: var(--c-ink); box-shadow: 0 0 0 3px var(--c-paper), 0 0 0 5px var(--c-ink); }

.page-title { padding-bottom: 14px; margin-bottom: 32px; font-size: var(--fs-3xl); border-bottom: var(--stroke-line) solid var(--c-ink); }
.layout { display: grid; grid-template-columns: minmax(0, 7fr) minmax(0, 5fr); gap: 32px; align-items: start; }
.panel { padding: 24px 28px 28px; background: var(--c-surface); border: 1.5px solid var(--c-ink); }
.panel h2 { margin-bottom: 18px; font-size: 19px; }
.sol { display: flex; gap: 16px; align-items: center; padding-bottom: 16px; border-bottom: 1px solid var(--c-line); }
.sol img { flex: none; width: 120px; height: 78px; object-fit: cover; background: #e2e4de; }
.name { font-size: 17px; font-weight: 700; }
.name:hover { text-decoration: underline; text-underline-offset: 4px; }
.meta { margin-top: 6px; font-size: 14px; color: var(--c-text-2); }
.items { width: 100%; margin-top: 8px; border-collapse: collapse; font-size: 15px; }
.items th, .items td { padding: 12px 6px; text-align: left; border-bottom: 1px solid var(--c-line); }
.items th { font-size: 13px; font-weight: 600; color: var(--c-text-2); }
.items small { display: block; font-size: 13px; color: var(--c-text-2); }
.items select { min-height: 40px; font-size: 15px; }
.num { text-align: right !important; white-space: nowrap; }
.total { display: flex; align-items: baseline; justify-content: flex-end; gap: 12px; margin-top: 18px; padding-top: 14px; font-size: 16px; font-weight: 600; border-top: var(--stroke-rule) solid var(--c-ink); }
.total strong { font-size: 32px; font-weight: 700; line-height: 1; }
.tip { margin-top: 10px; text-align: right; font-size: 13px; color: var(--c-text-3); }
.form { display: flex; flex-direction: column; gap: 16px; }
.form h2 { margin-bottom: 0; }
.guest { margin-top: -4px; font-size: 14px; color: var(--c-text-2); }
.field i { margin-left: 2px; color: var(--c-danger); font-style: normal; }
.agree { display: flex; gap: 10px; align-items: flex-start; font-size: 14px; line-height: 1.6; color: var(--c-text-2); cursor: pointer; }
.agree .check { margin-top: 2px; }
.agree.err { color: var(--c-danger); }
.agree-err { margin-top: -10px; }
.submit { min-height: 54px; font-size: 18px; }
@media (max-width: 1023px) {
  .layout { grid-template-columns: 1fr; }
}
@media (max-width: 599px) {
  .page { padding-top: 28px; }
  .panel { padding: 18px 16px 20px; }
  .items thead { display: none; }
  .items tr { display: grid; grid-template-columns: 1fr auto; gap: 8px; padding: 12px 0; border-bottom: 1px solid var(--c-line); }
  .items td { padding: 0; border: 0; }
  .items td:first-child { grid-column: 1 / -1; }
  .items tr { align-items: center; }
  .items td:nth-child(2) { text-align: left !important; }
  .items td:nth-child(4) { grid-column: 1 / -1; font-weight: 700; }
  .tip { text-align: left; }
}
</style>
