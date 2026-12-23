<script setup>
// 内页页头：面包屑 + 标题 + 一句说明。
// 原站的 banner 图片自带文字（如"当前位置：首页 > 关于我们"），改版后不再使用；image 参数保留只为兼容旧调用。
defineProps({
  image: { type: String, default: '' },
  title: { type: String, required: true },
  subtitle: { type: String, default: '' },
  parent: { type: Object, default: null }, // { label, to }
})
</script>

<template>
  <div class="page-hero">
    <div class="inner">
      <nav class="crumbs" aria-label="面包屑">
        <RouterLink to="/">首页</RouterLink>
        <template v-if="parent"><span aria-hidden="true">/</span><RouterLink :to="parent.to">{{ parent.label }}</RouterLink></template>
        <span aria-hidden="true">/</span><span aria-current="page">{{ title }}</span>
      </nav>
      <h1>{{ title }}</h1>
      <p v-if="subtitle" class="sub">{{ subtitle }}</p>
    </div>
  </div>
</template>

<style scoped>
.page-hero { max-width: var(--wide-w); margin: 0 auto; padding: var(--page-top) var(--gutter) 0; }
.crumbs { display: flex; flex-wrap: wrap; gap: 8px; font-size: 13px; color: var(--c-text-3); }
.crumbs a { color: var(--c-text-2); }
.crumbs a:hover { color: var(--c-text); }
h1 { margin-top: 16px; font-size: var(--fs-3xl); line-height: 1.3; }
.sub { margin-top: 12px; max-width: var(--measure); font-size: var(--fs-md); color: var(--c-text-2); text-wrap: pretty; }
</style>
