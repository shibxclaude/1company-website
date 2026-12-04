<script setup>
// 公司资质图标：统一的墨线图标（2.5 线宽、圆角端点），不带颜色
defineProps({ name: { type: String, required: true } })
</script>

<template>
  <svg class="cred-icon" viewBox="0 0 48 48" width="48" height="48" aria-hidden="true">
    <!-- 高新技术企业：楼宇 -->
    <g v-if="name === 'building'">
      <path d="M8 42V12l16-5v35M24 42V18h14v24M4 42h40" />
      <path d="M14 16v2M18 16v2M14 23v2M18 23v2M14 30v2M18 30v2M30 24v2M30 31v2" />
    </g>
    <!-- 商标证书：证书 + 印章 -->
    <g v-else-if="name === 'certificate'">
      <path d="M30 40H8V6h28v14" />
      <path d="M14 14h16M14 21h10M14 28h6" />
      <circle cx="35" cy="30" r="7" />
      <path d="M31 36l-2 8 6-3 6 3-2-8" />
    </g>
    <!-- 软件著作权：叠层 -->
    <g v-else-if="name === 'stack'">
      <path d="M24 6l18 9-18 9-18-9z" />
      <path d="M6 24l18 9 18-9M6 33l18 9 18-9" />
    </g>
    <!-- 技术专利：奖章 -->
    <g v-else>
      <circle cx="24" cy="19" r="12" />
      <path d="M24 12l2.2 4.6 5 .6-3.7 3.4 1 5-4.5-2.5-4.5 2.5 1-5-3.7-3.4 5-.6z" />
      <path d="M17 29l-4 14 6-3 4 5 1-5M31 29l4 14-6-3-4 5" />
    </g>
  </svg>
</template>

<style scoped>
.cred-icon { display: block; flex: none; fill: none; stroke: var(--c-ink); stroke-width: 2.5; stroke-linecap: round; stroke-linejoin: round; }
</style>
