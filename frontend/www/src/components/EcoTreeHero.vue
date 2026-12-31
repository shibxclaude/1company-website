<script setup>
import { ref } from 'vue'
import { useEcoScene } from '../composables/useEcoScene.js'
import { ecoLayers } from '../data/ecosystem.js'

const stage = ref(null)
const { status } = useEcoScene(stage, { lazy: true, zoom: false, labelMode: 'front' })
const flow = [...ecoLayers].reverse()
</script>

<template>
  <section class="ecosystem" aria-labelledby="eco-title">
    <div class="container">
      <div>
        <h2 id="eco-title">产品生态</h2>
        <p>设备数据汇聚到物联网平台，帮助警务室、政务大厅和城市指挥中心及时发现异常。</p>
        <ol class="flow" aria-label="数据流向">
          <li v-for="layer in flow" :key="layer.id" :style="{ '--dot': layer.color }">{{ layer.name }}</li>
        </ol>
        <RouterLink to="/products/ecosystem">查看完整产品生态图</RouterLink>
      </div>
      <div ref="stage" class="stage" role="img" aria-label="产品生态图，展示数据从设备感知到智能应用的四层结构">
        <img v-if="status === 'fallback'" src="/images/chanpinshengtai.png" alt="" width="1920" height="1842" loading="lazy" />
        <span v-else-if="status === 'loading'">正在加载三维生态图…</span>
      </div>
    </div>
  </section>
</template>

<style scoped>
.ecosystem { color: #ccc; background: #161617; }
.container {
  display: grid;
  grid-template-columns: minmax(0, 2fr) minmax(0, 3fr);
  align-items: center;
  gap: 48px;
  padding-block: 48px;
}
h2 { color: white; font-size: clamp(28px, 3.4vw, 40px); line-height: 1.2; font-weight: 600; letter-spacing: -0.02em; }
p { margin-top: 20px; font-size: 17px; line-height: 1.7; }
.flow { display: flex; flex-wrap: wrap; gap: 8px 16px; margin-block: 28px; font-size: 14px; }
.flow li { display: flex; align-items: center; gap: 6px; }
.flow li::before { content: ''; width: 7px; height: 7px; border-radius: 50%; background: var(--dot); }
a { display: inline-flex; align-items: center; gap: 8px; min-height: 44px; font-size: 17px; color: #2997ff; }
a:hover { text-decoration: underline; text-underline-offset: 3px; }
a::after {
  content: '';
  width: 0.43em;
  height: 0.43em;
  border: solid currentColor;
  border-width: 1.5px 1.5px 0 0;
  transform: rotate(45deg);
}
.stage { position: relative; display: grid; place-items: center; height: 540px; }
.stage :deep(.eco-label) { --depth: 0; transition: opacity 0.12s; }
.stage img { position: absolute; height: 100%; width: 100%; object-fit: contain; background: white; border-radius: 18px; }
@media (max-width: 991px) {
  .container { grid-template-columns: 1fr; justify-items: center; text-align: center; gap: 8px; }
  p { max-width: 28em; text-wrap: balance; margin-inline: auto; font-size: 16px; }
  .flow { justify-content: center; margin-block: 20px 8px; gap: 6px 12px; font-size: 13px; }
  .stage { width: 100%; max-width: 540px; height: clamp(340px, 100vw, 500px); }
}
@media (max-width: 359px) {
  .flow { display: grid; grid-template-columns: repeat(2, auto); gap: 8px 24px; }
}
</style>
