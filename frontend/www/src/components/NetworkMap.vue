<script setup>
// 首页首屏的区域线网图：墨黑主干把卡口、社区、派出所、物联感知、政务数据的数据汇入"指挥中心"换乘枢纽，
// 每个解决方案是一条从枢纽出发的彩色线路，终点站标出线路编号、名称和起售价。
// 线路只走水平、垂直和 45° 方向。桌面版带方案名与价格；窄屏用紧凑版，只标线路编号（方案名见下方线路目录）。
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { lineOf } from '../utils/lines.js'
import { money } from '../utils/money.js'

const props = defineProps({
  solutions: { type: Array, default: () => [] },
  hot: { type: String, default: null }, // 当前高亮的方案 slug
})
const emit = defineEmits(['hover'])
const router = useRouter()
function go(e, slug) {
  if (e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return
  e.preventDefault()
  router.push(`/solutions/${slug}`)
}

const MAX = 8
// 站名换行：每行最多 per 个字，最多 rows 行，超出部分用省略号
function wrap(s, per, rows) {
  const out = []
  for (let i = 0; i < s.length && out.length < rows; i += per) out.push(s.slice(i, i + per))
  if (s.length > per * rows) out[rows - 1] = `${out[rows - 1].slice(0, per - 1)}…`
  return out
}
const priceText = (s) => (s.minPrice == null ? '价格以咨询为准' : `${money(s.minPrice).replace(/\.00$/, '')}${s.priceUnit === '年' ? '/年' : ''}${s.multipleVersions ? ' 起' : ''}`)

// 两种版式的几何参数
const LAYOUTS = {
  wide: {
    w: 800, h: 560,
    hub: { x: 330, top: 120, bottom: 400 },
    trunk: 'M30 500 H290 L330 460 V400',
    stations: [
      { name: '卡口', x: 30, y: 500, lx: 30, ly: 534, anchor: 'middle' },
      { name: '社区', x: 105, y: 500, lx: 105, ly: 534, anchor: 'middle' },
      { name: '派出所', x: 180, y: 500, lx: 180, ly: 534, anchor: 'middle' },
      { name: '物联感知', x: 255, y: 500, lx: 255, ly: 534, anchor: 'middle' },
      { name: '政务数据', x: 330, y: 440, lx: 316, ly: 445, anchor: 'end' },
    ],
    river: 'M-20 250 C 80 230 150 300 240 290 S 380 210 470 250 S 640 330 820 300',
    out: { x0: 342, x1: 370, xT: 470, spanTop: 56, spanBottom: 480 },
    label: { per: 12, rows: 2, size: 18, gap: 20, price: true, dx: 62 },
  },
  compact: {
    w: 390, h: 430,
    hub: { x: 150, top: 60, bottom: 300 },
    trunk: 'M24 380 H130 L150 360 V300',
    stations: [
      { name: '卡口', x: 24, y: 380, lx: 24, ly: 410, anchor: 'start' },
      { name: '社区', x: 72, y: 380, lx: 72, ly: 410, anchor: 'middle' },
      { name: '派出所', x: 118, y: 380, lx: 118, ly: 410, anchor: 'middle' },
      { name: '物联感知', x: 150, y: 346, lx: 136, ly: 351, anchor: 'end' },
      { name: '政务数据', x: 150, y: 318, lx: 136, ly: 323, anchor: 'end' },
    ],
    river: 'M-20 190 C 60 170 120 230 190 220 S 300 160 410 200',
    out: { x0: 162, x1: 180, xT: 224, spanTop: 40, spanBottom: 330 },
    label: { per: 7, rows: 3, size: 15, gap: 17, price: false, dx: 58 },
  },
}

function build(L) {
  const list = props.solutions.slice(0, MAX)
  const n = list.length
  const { hub, out } = L
  const lines = list.map((s, i) => {
    const line = lineOf(i)
    const yOut = Math.round(hub.top + 20 + ((hub.bottom - hub.top - 40) * (i + 0.5)) / n)
    const yT = Math.round(out.spanTop + ((out.spanBottom - out.spanTop) * (i + 0.5)) / Math.max(n, 1))
    const d = Math.min(Math.abs(yT - yOut), out.xT - out.x1 - 12)
    const yEnd = yOut + Math.sign(yT - yOut) * d
    return {
      slug: s.slug,
      name: s.name,
      line,
      path: `M${out.x0} ${yOut} H${out.x1} L${out.x1 + d} ${yEnd} H${out.xT}`,
      yOut,
      yT: yEnd,
      nameLines: L.label ? wrap(s.name, L.label.per, L.label.rows) : [],
      price: priceText(s),
    }
  })
  return { ...L, lines }
}

const wide = computed(() => build(LAYOUTS.wide))
const compact = computed(() => build(LAYOUTS.compact))
const views = computed(() => [
  { key: 'wide', ...wide.value },
  { key: 'compact', ...compact.value },
])
const summary = computed(() =>
  props.solutions.length
    ? `区域线网图：卡口、社区、派出所、物联感知、政务数据汇入指挥中心，${props.solutions.length} 套解决方案从指挥中心出发：${props.solutions.map((s) => s.name).join('、')}。`
    : '区域线网图：卡口、社区、派出所、物联感知、政务数据汇入指挥中心。',
)
// 站名基线：有价格时整体上移，名称与价格作为一组以终点站为中心
const nameY = (v, l) => l.yT + (v.label.price ? -2 : 6) - ((l.nameLines.length - 1) * v.label.gap) / 2
const state = (slug) => (props.hot ? (props.hot === slug ? 'is-hot' : 'is-dim') : '')
</script>

<template>
  <figure class="netmap" :class="{ 'has-hot': hot }">
    <svg
      v-for="v in views"
      :key="v.key"
      :class="['map', `map--${v.key}`]"
      :viewBox="`0 0 ${v.w} ${v.h}`"
      role="group"
      :aria-label="summary"
    >
      <!-- 河流：线网图的地理底 -->
      <path class="river" :d="v.river" />

      <!-- 方案线路 -->
      <g
        v-for="(l, i) in v.lines"
        :key="l.slug"
        class="route"
        :class="state(l.slug)"
        :style="{ '--lc': l.line.color, '--i': i }"
        @mouseenter="emit('hover', l.slug)"
        @mouseleave="emit('hover', null)"
      >
        <path class="route-path" :d="l.path" pathLength="1" />
        <circle class="terminal" :cx="v.out.xT" :cy="l.yT" r="7" />
        <a :href="`/solutions/${l.slug}`" class="route-link" :aria-label="`${l.line.no} ${l.name}`" @click="go($event, l.slug)" @focus="emit('hover', l.slug)" @blur="emit('hover', null)">
          <rect class="badge" :x="v.out.xT + 16" :y="l.yT - 12" width="36" height="24" rx="3" />
          <text class="badge-no" :class="{ 'on-light': l.line.light }" :x="v.out.xT + 34" :y="l.yT + 6">{{ l.line.no }}</text>
          <text
            class="route-name"
            :style="{ fontSize: `${v.label.size}px` }"
            :x="v.out.xT + v.label.dx"
            :y="nameY(v, l)"
          >
            <tspan v-for="(t, k) in l.nameLines" :key="k" :x="v.out.xT + v.label.dx" :dy="k ? v.label.gap : 0">{{ t }}</tspan>
          </text>
          <text
            v-if="v.label.price"
            class="route-price"
            :x="v.out.xT + v.label.dx"
            :y="nameY(v, l) + (l.nameLines.length - 1) * v.label.gap + 21"
          >{{ l.price }}</text>
        </a>
      </g>

      <!-- 数据主干 -->
      <path class="trunk" :d="v.trunk" pathLength="1" />
      <g class="stations">
        <g v-for="s in v.stations" :key="s.name">
          <circle :cx="s.x" :cy="s.y" r="7" class="station" />
          <text :x="s.lx" :y="s.ly" :text-anchor="s.anchor" class="station-name">{{ s.name }}</text>
        </g>
      </g>

      <!-- 指挥中心：换乘枢纽 -->
      <rect class="hub" :x="v.hub.x - 13" :y="v.hub.top" width="26" :height="v.hub.bottom - v.hub.top" rx="13" />
      <text class="hub-name" :x="v.hub.x" :y="v.hub.top - 16" text-anchor="middle">指挥中心</text>
    </svg>
  </figure>
</template>

<style scoped>
.netmap { margin: 0; }
.map { display: block; width: 100%; height: auto; overflow: visible; }
.map--compact { display: none; }

.river { fill: none; stroke: #dfe8ee; stroke-width: 34; stroke-linecap: round; }

.trunk {
  fill: none;
  stroke: var(--c-ink);
  stroke-width: 9;
  stroke-linecap: round;
  stroke-linejoin: round;
  stroke-dasharray: 1;
  animation: draw 0.9s var(--ease-out) backwards;
}
.station { fill: #fff; stroke: var(--c-ink); stroke-width: 3.5; }
.station-name { font-size: 17px; font-weight: 600; fill: var(--c-ink); }
.hub { fill: #fff; stroke: var(--c-ink); stroke-width: 4.5; }
.hub-name { font-family: var(--font-display); font-size: 19px; font-weight: 900; fill: var(--c-ink); }

.route { transition: opacity 0.25s var(--ease-out); }
.route-path {
  fill: none;
  stroke: var(--lc);
  stroke-width: 7;
  stroke-linejoin: round;
  stroke-dasharray: 1;
  animation: draw 0.8s var(--ease-out) backwards;
  animation-delay: calc(0.55s + var(--i) * 0.08s);
  transition: stroke-width 0.2s var(--ease-out);
}
.terminal { fill: #fff; stroke: var(--lc); stroke-width: 4; }
.badge { fill: var(--lc); }
.badge-no { font-family: var(--font-num); font-size: 15px; font-weight: 700; fill: #fff; text-anchor: middle; }
.badge-no.on-light { fill: var(--c-ink); }
.route-name { font-weight: 700; fill: var(--c-ink); }
.route-price { font-family: var(--font-num); font-size: 16px; font-weight: 600; fill: var(--c-text-2); }
.route-link { cursor: pointer; outline: none; }
.route-link:hover .route-name, .route-link:focus-visible .route-name { text-decoration: underline; }
.route-link:focus-visible .badge { stroke: var(--c-ink); stroke-width: 3; }

.route.is-dim { opacity: 0.16; }
.route.is-hot .route-path { stroke-width: 11; }

@keyframes draw { from { stroke-dashoffset: 1; } to { stroke-dashoffset: 0; } }

@media (max-width: 767px) {
  .map--wide { display: none; }
  .map--compact { display: block; }
  .station-name { font-size: 14px; }
  .badge-no { font-size: 16px; }
}
@media (prefers-reduced-motion: reduce) {
  .trunk, .route-path { animation: none; }
}
</style>
