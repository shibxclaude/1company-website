<script setup>
// 首页首屏右侧：产品生态三维树（精简版）。不响应滚轮、只显示朝向镜头的标签；下方按数据流向（自下而上）列出四层，可单独查看某一层。
import { computed, ref } from 'vue'
import { useEcoScene } from '../composables/useEcoScene.js'
import { ecoLayers } from '../data/ecosystem.js'

const stage = ref(null)
const { status, scene } = useEcoScene(stage, { zoom: false, labelMode: 'front' })
const flow = [...ecoLayers].reverse()
const active = ref(null)
const role = computed(() => flow.find((l) => l.id === active.value)?.role || (status.value === 'fallback' ? '数据自下而上汇聚。' : '数据自下而上汇聚，点层名可单独查看。'))

function select(id) {
  active.value = active.value === id ? null : id
  scene.value?.focus(active.value)
}
</script>

<template>
  <figure class="eco-hero">
    <div ref="stage" class="eco-stage" :class="`is-${status}`" role="img" aria-label="产品生态三维图：感知层的设备与场所采集数据，经传输层汇聚，支撑业务应用层与智能应用层">
      <img
        v-if="status === 'fallback'"
        class="eco-fallback"
        src="/images/chanpinshengtai.png"
        alt=""
        width="1920"
        height="1842"
      />
    </div>
    <div v-if="status !== 'fallback'" class="flow" role="group" aria-label="按层查看，数据自左向右流动">
      <button v-for="l in flow" :key="l.id" type="button" :class="{ on: active === l.id }" :aria-pressed="active === l.id" :disabled="status !== 'ready'" @click="select(l.id)">{{ l.name }}</button>
    </div>
    <figcaption>
      <span aria-live="polite">{{ role }}</span>
      <RouterLink to="/products/ecosystem" class="more">查看完整产品生态图</RouterLink>
    </figcaption>
  </figure>
</template>

<style scoped>
.eco-stage { position: relative; height: 480px; }
.eco-fallback { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: contain; background: var(--c-white); border-radius: var(--radius); }
.flow { display: grid; grid-template-columns: repeat(auto-fit, minmax(110px, 1fr)); gap: 4px; padding: 4px; background: var(--c-panel); border-radius: var(--radius); box-shadow: inset 0 0 0 1px var(--c-line); }
.flow button { min-height: 44px; padding: 0 8px; font-size: 14px; font-weight: 500; white-space: nowrap; color: var(--c-text-2); background: none; border: 0; border-radius: var(--radius-sm); transition: background-color 0.15s ease-out; }
.flow button:hover:not(:disabled) { color: var(--c-text); background: var(--c-raise); }
.flow button.on, .flow button.on:hover { color: var(--c-on-brand); background: var(--c-brand); }
.flow button:disabled { cursor: default; }
figcaption { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 4px 24px; margin-top: 12px; font-size: 14px; color: var(--c-text-2); }
.more { color: var(--c-brand); text-decoration: underline; text-underline-offset: 3px; }
@media (max-width: 767px) { .eco-stage { height: 400px; } }
</style>
