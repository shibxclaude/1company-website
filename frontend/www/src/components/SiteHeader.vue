<script setup>
import { ref, computed, watch, onMounted, onBeforeUnmount } from 'vue'
import { useRoute } from 'vue-router'
import { company, nav as baseNav } from '../data/site.js'
import { useCatalogStore } from '../stores/catalog.js'
import { useUserStore } from '../stores/user.js'
import { useSiteStore } from '../stores/site.js'

const catalog = useCatalogStore()
const user = useUserStore()
const site = useSiteStore()
const nav = computed(() =>
  baseNav.map((item) =>
    item.dynamic === 'solutions' ? { ...item, children: [...catalog.navSolutions, ...item.children] } : item,
  ),
)
const route = useRoute()
const activeKey = computed(() => route.meta.nav)
const scrolled = ref(false)
const menuOpen = ref(false)

function onScroll() {
  scrolled.value = window.scrollY > 24
}
onMounted(() => {
  onScroll()
  window.addEventListener('scroll', onScroll, { passive: true })
})
onBeforeUnmount(() => window.removeEventListener('scroll', onScroll))

watch(() => route.fullPath, () => { menuOpen.value = false })
watch(menuOpen, (open) => {
  if (typeof document !== 'undefined') document.body.style.overflow = open ? 'hidden' : ''
})
</script>

<template>
  <header class="site-header" :class="{ 'is-scrolled': scrolled, 'is-solid': route.meta.solidHeader }">
    <div class="bar">
      <RouterLink to="/" class="logo" aria-label="一零科技首页">
        <img src="/images/logo.svg" alt="" width="40" height="26" />一零科技
      </RouterLink>

      <nav class="pc-nav" aria-label="主导航">
        <ul>
          <li v-for="item in nav" :key="item.key" class="pc-item" :class="{ 'has-children': item.children }">
            <RouterLink :to="item.to" class="pc-link" :class="{ active: activeKey === item.key }">
              {{ item.label }}
            </RouterLink>
            <div v-if="item.children" class="dropdown">
              <RouterLink v-for="c in item.children" :key="c.to" :to="c.to">{{ c.label }}</RouterLink>
            </div>
          </li>
        </ul>
      </nav>

      <div class="right">
        <template v-if="site.shopEnabled">
          <RouterLink v-if="user.loggedIn" to="/user/orders" class="user-link">我的订单</RouterLink>
          <RouterLink v-else to="/user/login" class="user-link">登录 / 注册</RouterLink>
        </template>
        <p class="side-phone">咨询电话<a class="num" :href="`tel:${company.phone}`">{{ company.phoneDisplay }}</a></p>
      </div>

      <button
        class="menu-btn"
        type="button"
        aria-label="打开菜单"
        :aria-expanded="menuOpen"
        aria-controls="mobile-menu"
        @click="menuOpen = true"
      >
        菜单
      </button>
    </div>

    <div id="mobile-menu" class="mobile-menu" :class="{ open: menuOpen }" :aria-hidden="!menuOpen">
      <div class="m-top">
        <span class="logo"><img src="/images/logo.svg" alt="" width="40" height="26" />一零科技</span>
        <button class="close-btn" type="button" aria-label="关闭菜单" @click="menuOpen = false">
          <svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 4l12 12M16 4L4 16" /></svg>
        </button>
      </div>
      <ul>
        <li v-for="item in nav" :key="item.key">
          <RouterLink :to="item.to" :class="{ active: activeKey === item.key }" :tabindex="menuOpen ? 0 : -1">{{ item.label }}</RouterLink>
        </li>
        <li><RouterLink to="/price" :tabindex="menuOpen ? 0 : -1">价格公示</RouterLink></li>
        <li v-if="site.shopEnabled">
          <RouterLink :to="user.loggedIn ? '/user/orders' : '/user/login'" :class="{ active: activeKey === 'user' }" :tabindex="menuOpen ? 0 : -1">
            {{ user.loggedIn ? '我的订单' : '登录 / 注册' }}
          </RouterLink>
        </li>
      </ul>
      <a class="m-phone" :href="`tel:${company.phone}`" :tabindex="menuOpen ? 0 : -1">咨询电话 <span class="num">{{ company.phoneDisplay }}</span></a>
    </div>
  </header>
</template>

<style scoped>
/* 宽屏：固定在左侧的导航栏，二级菜单常驻展开；窄屏：顶栏 + 全屏菜单 */
.site-header {
  position: fixed;
  inset: 0 auto 0 0;
  z-index: 100;
  width: var(--side-w);
  background: var(--c-bg);
  border-right: 1px solid var(--c-line);
}
.bar { display: flex; flex-direction: column; height: 100%; padding: 24px 12px; overflow-y: auto; scrollbar-width: none; }
.bar::-webkit-scrollbar { display: none; }
.logo { display: flex; align-items: center; gap: 12px; min-height: 44px; padding: 0 8px; font-size: 17px; font-weight: 600; }
.logo img { display: block; width: 40px; height: 26px; }

.pc-nav { margin-top: 16px; }
.pc-link {
  display: flex;
  align-items: center;
  min-height: 36px;
  padding: 0 8px;
  font-size: 14px;
  border-radius: var(--radius-sm);
  transition: background-color 0.15s ease-out;
}
.pc-link:hover { background: var(--c-panel); }
.pc-link.active { background: var(--c-raise); }
.dropdown { margin: 2px 0 10px 8px; border-left: 1px solid var(--c-line); }
.dropdown a {
  display: block;
  margin-left: -1px;
  padding: 5px 4px 5px 13px;
  font-size: 13px;
  line-height: 20px;
  color: var(--c-text-2);
  border-left: 2px solid transparent;
}
.dropdown a:hover { color: var(--c-text); }
.dropdown a.router-link-exact-active { color: var(--c-brand); border-left-color: var(--c-brand); }

.right { margin: 20px 8px 0; padding-top: 20px; border-top: 1px solid var(--c-line); }
.user-link {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 44px;
  margin-bottom: 16px;
  font-weight: 500;
  background: var(--c-raise);
  border-radius: var(--radius-sm);
  box-shadow: inset 0 0 0 1px var(--c-line-2);
  transition: background-color 0.15s ease-out;
}
.user-link:hover { background: var(--c-raise-2); }
.side-phone { font-size: 13px; color: var(--c-text-3); }
.side-phone a { display: block; margin-top: 2px; font-size: 16px; font-weight: 500; color: var(--c-text); }

.menu-btn, .mobile-menu { display: none; }

@media (max-width: 1099px) {
  .site-header { inset: 0 0 auto 0; width: auto; height: var(--header-h); border-right: 0; border-bottom: 1px solid transparent; transition: border-color 0.2s; }
  .site-header.is-scrolled, .site-header.is-solid { border-bottom-color: var(--c-line); }
  .bar { flex-direction: row; align-items: center; justify-content: space-between; padding: 0 var(--gutter); }
  .logo { padding: 0; }
  .pc-nav, .right { display: none; }
  .menu-btn, .close-btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-width: 64px;
    height: 44px;
    padding: 0 12px;
    font-size: 14px;
    font-weight: 500;
    background: var(--c-raise);
    border: 0;
    border-radius: var(--radius-sm);
    box-shadow: inset 0 0 0 1px var(--c-line-2);
  }
  .close-btn svg { width: 18px; height: 18px; stroke: currentColor; stroke-width: 2; }
  .mobile-menu {
    position: fixed;
    inset: 0;
    z-index: 200;
    display: flex;
    flex-direction: column;
    padding: 0 var(--gutter) calc(32px + env(safe-area-inset-bottom));
    background: var(--c-bg);
    opacity: 0;
    visibility: hidden;
    transform: translateY(-8px);
    transition: opacity 0.2s ease-out, transform 0.2s ease-out, visibility 0.2s;
    overflow-y: auto;
    overscroll-behavior: contain;
  }
  .mobile-menu.open { opacity: 1; visibility: visible; transform: none; }
  .m-top { display: flex; flex: none; align-items: center; justify-content: space-between; height: var(--header-h); }
  .mobile-menu ul { margin-top: 12px; }
  .mobile-menu li a { display: block; padding: 14px 0; font-size: 18px; border-bottom: 1px solid var(--c-line); }
  .mobile-menu li a.active { color: var(--c-brand); }
  .m-phone { margin-top: auto; padding-top: 24px; font-size: 14px; color: var(--c-text-2); }
  .m-phone .num { font-size: 18px; color: var(--c-text); }
}
</style>
