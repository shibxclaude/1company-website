<script setup>
// 内页页头：面包屑画成一段线路（首页 → 上级栏目 → 当前页），下面是站台大字标题。
// line：解决方案详情页传入该方案的线路（颜色 + 编号），线路与编号牌都换成该色。image 参数保留只为兼容旧调用。
import { computed } from 'vue'
import LineBadge from './LineBadge.vue'

const props = defineProps({
  image: { type: String, default: '' },
  title: { type: String, required: true },
  subtitle: { type: String, default: '' },
  parent: { type: Object, default: null }, // { label, to }
  line: { type: Object, default: null }, // { no, color, light }
})
const stops = computed(() => [
  { label: '首页', to: '/' },
  ...(props.parent ? [props.parent] : []),
])
</script>

<template>
  <div class="page-hero" :style="line ? { '--lc': line.color } : null">
    <div class="inner">
      <nav class="route" aria-label="面包屑">
        <ol>
          <li v-for="s in stops" :key="s.to"><RouterLink :to="s.to">{{ s.label }}</RouterLink></li>
          <li class="here" aria-current="page"><span>{{ title }}</span></li>
        </ol>
      </nav>
      <div class="title-row">
        <LineBadge v-if="line" :line="line" class="badge" />
        <h1 class="display">{{ title }}</h1>
      </div>
      <p v-if="subtitle" class="sub">{{ subtitle }}</p>
    </div>
  </div>
</template>

<style scoped>
.page-hero { --lc: var(--c-ink); padding: 36px 0 48px; }
.inner { max-width: var(--wide-w); margin: 0 auto; padding: 0 var(--gutter); }

/* 面包屑线路：站点之间由一条粗线连起，线一直延伸到版心右侧 */
.route ol { position: relative; display: flex; align-items: flex-start; gap: 0; }
.route ol::before {
  content: '';
  position: absolute;
  left: 8px;
  right: 0;
  top: 8px;
  height: 5px;
  background: var(--lc);
}
.route li { position: relative; display: flex; flex-direction: column; align-items: flex-start; min-width: 0; padding-right: 48px; }
.route li::before {
  content: '';
  position: relative;
  z-index: 1;
  width: 21px;
  height: 21px;
  background: #fff;
  border: 4px solid var(--lc);
  border-radius: 50%;
}
.route li.here::before { background: var(--lc); box-shadow: 0 0 0 3px var(--c-paper), 0 0 0 5px var(--lc); }
.route a, .route span { margin-top: 8px; font-size: 14px; color: var(--c-text-2); white-space: nowrap; }
.route a:hover { color: var(--c-ink); text-decoration: underline; text-underline-offset: 4px; }
.route .here span { max-width: 18em; overflow: hidden; text-overflow: ellipsis; font-weight: 700; color: var(--c-ink); }

.title-row { display: flex; align-items: center; gap: 16px; margin-top: 36px; }
.badge { height: 40px; min-width: 52px; font-size: 22px; }
h1 { font-size: var(--fs-3xl); line-height: 1.15; max-width: 20em; }
.sub { margin-top: 16px; max-width: 40em; font-size: 18px; line-height: 1.7; color: var(--c-text-2); }

@media (max-width: 767px) {
  .page-hero { padding: 24px 0 32px; }
  .route li { padding-right: 28px; }
  .route .here span { max-width: 9em; }
  .title-row { margin-top: 24px; gap: 12px; }
  .badge { height: 32px; min-width: 42px; font-size: 18px; }
  .sub { font-size: 16px; }
}
</style>
