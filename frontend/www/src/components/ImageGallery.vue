<script setup>
// 详情页图集轮播：大图 + 缩略图，支持左右切换与触摸滑动
import { ref, computed, watch } from 'vue'

const props = defineProps({
  images: { type: Array, default: () => [] },
  alt: { type: String, default: '' },
})
const list = computed(() => props.images.filter(Boolean))
const index = ref(0)
watch(list, () => { index.value = 0 })
let touchX = null

function go(i) {
  const n = list.value.length
  if (n) index.value = (i + n) % n
}
function onTouchStart(e) { touchX = e.touches[0].clientX }
function onTouchEnd(e) {
  if (touchX === null) return
  const dx = e.changedTouches[0].clientX - touchX
  if (Math.abs(dx) > 40) go(index.value + (dx < 0 ? 1 : -1))
  touchX = null
}
</script>

<template>
  <div v-if="list.length" class="gallery">
    <div class="stage" @touchstart.passive="onTouchStart" @touchend="onTouchEnd">
      <img :src="list[index]" :alt="`${alt}（${index + 1}/${list.length}）`" />
      <template v-if="list.length > 1">
        <button type="button" class="nav prev" aria-label="上一张" @click="go(index - 1)"><svg viewBox="0 0 12 20" aria-hidden="true"><path d="M10 2L2 10l8 8" /></svg></button>
        <button type="button" class="nav next" aria-label="下一张" @click="go(index + 1)"><svg viewBox="0 0 12 20" aria-hidden="true"><path d="M2 2l8 8-8 8" /></svg></button>
        <span class="counter num">{{ index + 1 }} / {{ list.length }}</span>
      </template>
    </div>
    <div v-if="list.length > 1" class="thumbs">
      <button
        v-for="(src, i) in list"
        :key="src + i"
        type="button"
        :class="{ on: i === index }"
        :aria-label="`第 ${i + 1} 张`"
        @click="go(i)"
      >
        <img :src="src" alt="" loading="lazy" />
      </button>
    </div>
  </div>
</template>

<style scoped>
.stage {
  position: relative;
  aspect-ratio: 14 / 9;
  overflow: hidden;
  background: #e8e9e4;
  border: 1.5px solid var(--c-ink);
}
.stage img { width: 100%; height: 100%; object-fit: contain; }
.nav {
  position: absolute;
  top: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 44px;
  height: 56px;
  margin-top: -28px;
  background: var(--c-ink);
  border: 0;
}
.nav svg { width: 12px; height: 20px; fill: none; stroke: #fff; stroke-width: 2.5; }
.nav:hover { background: var(--line-1); }
.prev { left: 0; }
.next { right: 0; }
.counter {
  position: absolute;
  right: 0;
  bottom: 0;
  padding: 4px 12px;
  font-size: 15px;
  font-weight: 600;
  color: #fff;
  background: var(--c-ink);
}
.thumbs { display: flex; gap: 8px; margin-top: 10px; overflow-x: auto; }
.thumbs button {
  flex: none;
  width: 80px;
  height: 52px;
  padding: 0;
  overflow: hidden;
  background: #e8e9e4;
  border: 2px solid transparent;
  opacity: 0.7;
  transition: opacity 0.15s;
}
.thumbs button:hover { opacity: 1; }
.thumbs button.on { border-color: var(--c-ink); opacity: 1; }
.thumbs img { width: 100%; height: 100%; object-fit: cover; }
</style>
