<script setup>
defineProps({
  loading: { type: Boolean, default: false },
  error: { type: String, default: '' },
  empty: { type: Boolean, default: false },
  emptyText: { type: String, default: '暂无数据' },
})
defineEmits(['retry'])
</script>

<template>
  <div v-if="loading" class="state" role="status">
    <span class="dots" aria-hidden="true"><i /><i /><i /></span>加载中…
  </div>
  <div v-else-if="error" class="state error" role="alert">
    <p>{{ error }}</p>
    <button type="button" class="btn btn--sm" @click="$emit('retry')">重新加载</button>
  </div>
  <div v-else-if="empty" class="state empty">
    <p>{{ emptyText }}</p>
    <slot name="empty" />
  </div>
  <slot v-else />
</template>

<style scoped>
.state { display: flex; flex-direction: column; align-items: center; gap: 14px; padding: 72px var(--gutter); font-size: 16px; color: var(--c-text-2); text-align: center; }
.error { color: var(--c-danger); }
/* 加载：一段线路上依次亮起的三个站点 */
.dots { position: relative; display: flex; gap: 22px; }
.dots::before { content: ''; position: absolute; left: 4px; right: 4px; top: 6px; height: 3px; background: #c9cbc5; }
.dots i { position: relative; width: 15px; height: 15px; background: #fff; border: 3px solid var(--c-ink); border-radius: 50%; animation: stop 1.2s infinite; }
.dots i:nth-child(2) { animation-delay: 0.2s; }
.dots i:nth-child(3) { animation-delay: 0.4s; }
@keyframes stop { 0%, 60%, 100% { background: #fff; } 20% { background: var(--c-ink); } }
</style>
