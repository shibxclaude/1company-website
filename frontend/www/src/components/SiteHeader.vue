<script setup>
import { ref, computed, watch, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { useRoute } from 'vue-router'
import { nav as baseNav, company } from '../data/site.js'
import { useCatalogStore } from '../stores/catalog.js'
import { useUserStore } from '../stores/user.js'
import { useSiteStore } from '../stores/site.js'
import { lineOf } from '../utils/lines.js'

const catalog = useCatalogStore()
const user = useUserStore()
const site = useSiteStore()
// 解决方案下拉：每个方案带上它的线路色
const nav = computed(() =>
  baseNav.map((item) =>
    item.dynamic === 'solutions'
      ? { ...item, children: [...catalog.navSolutions.map((c, i) => ({ ...c, line: lineOf(i) })), ...item.children] }
      : item,
  ),
)
const route = useRoute()
const activeKey = computed(() => route.meta.nav)
const scrolled = ref(false)
const menuOpen = ref(false)
const menuBtn = ref(null)
const closeBtn = ref(null)

function onScroll() {
  scrolled.value = window.scrollY > 8
}
function onKey(e) {
  if (e.key === 'Escape' && menuOpen.value) menuOpen.value = false
}
onMounted(() => {
  onScroll()
  window.addEventListener('scroll', onScroll, { passive: true })
  window.addEventListener('keydown', onKey)
})
onBeforeUnmount(() => {
  window.removeEventListener('scroll', onScroll)
  window.removeEventListener('keydown', onKey)
  if (typeof document !== 'undefined') document.body.style.overflow = ''
})

watch(() => route.fullPath, () => { menuOpen.value = false })
watch(menuOpen, async (open) => {
  if (typeof document === 'undefined') return
  document.body.style.overflow = open ? 'hidden' : ''
  await nextTick()
  ;(open ? closeBtn.value : menuBtn.value)?.focus?.()
})
</script>

<template>
  <header class="site-header" :class="{ 'is-scrolled': scrolled, 'is-solid': route.meta.solidHeader }">
    <div class="bar">
      <RouterLink to="/" class="logo" aria-label="一零科技首页">
        <img src="/images/logo-ink.png" alt="一零科技" width="150" height="42" />
      </RouterLink>

      <nav class="pc-nav" aria-label="主导航">
        <ul>
          <li v-for="item in nav" :key="item.key" class="pc-item" :class="{ 'has-children': item.children }">
            <RouterLink :to="item.to" class="pc-link" :class="{ active: activeKey === item.key }">
              {{ item.label }}
              <svg v-if="item.children" class="caret" viewBox="0 0 10 6" aria-hidden="true"><path d="M1 1l4 4 4-4" /></svg>
            </RouterLink>
            <div v-if="item.children" class="dropdown">
              <RouterLink v-for="c in item.children" :key="c.to" :to="c.to" :style="c.line ? { '--lc': c.line.color } : null">
                <span class="dd-stop" :class="{ 'has-line': c.line }" aria-hidden="true" />
                <span class="dd-text">{{ c.label }}</span>
              </RouterLink>
            </div>
          </li>
        </ul>
      </nav>

      <div class="right">
        <RouterLink to="/price" class="price-link" :class="{ active: route.path === '/price' }">价格公示</RouterLink>
        <template v-if="site.shopEnabled">
          <RouterLink v-if="user.loggedIn" to="/user/orders" class="user-link">我的订单</RouterLink>
          <RouterLink v-else to="/user/login" class="user-link">登录 / 注册</RouterLink>
        </template>
      </div>

      <button
        ref="menuBtn"
        class="menu-btn"
        type="button"
        aria-label="打开菜单"
        :aria-expanded="menuOpen"
        aria-controls="mobile-menu"
        @click="menuOpen = true"
      >
        <span /><span /><span />
      </button>
    </div>

    <div id="mobile-menu" class="mobile-menu" :class="{ open: menuOpen }" :aria-hidden="!menuOpen" role="dialog" aria-modal="true" aria-label="网站菜单">
      <div class="m-top">
        <img src="/images/logo-ink.png" alt="一零科技" width="129" height="36" />
        <button ref="closeBtn" class="close-btn" type="button" aria-label="关闭菜单" :tabindex="menuOpen ? 0 : -1" @click="menuOpen = false">
          <svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 4l12 12M16 4L4 16" /></svg>
        </button>
      </div>
      <!-- 手机菜单画成一条竖向线路，每个栏目是一站 -->
      <ul class="m-route">
        <li v-for="item in nav" :key="item.key">
          <RouterLink :to="item.to" :class="{ active: activeKey === item.key }" :tabindex="menuOpen ? 0 : -1">{{ item.label }}</RouterLink>
        </li>
        <li><RouterLink to="/price" :class="{ active: route.path === '/price' }" :tabindex="menuOpen ? 0 : -1">价格公示</RouterLink></li>
        <li v-if="site.shopEnabled">
          <RouterLink :to="user.loggedIn ? '/user/orders' : '/user/login'" :class="{ active: activeKey === 'user' }" :tabindex="menuOpen ? 0 : -1">
            {{ user.loggedIn ? '我的订单' : '登录 / 注册' }}
          </RouterLink>
        </li>
      </ul>
      <a class="m-phone" :href="`tel:${company.phone}`" :tabindex="menuOpen ? 0 : -1">
        <span>咨询电话</span>
        <strong class="num">{{ company.phoneDisplay }}</strong>
      </a>
    </div>
  </header>
  <div class="header-spacer" aria-hidden="true" />
</template>

<style scoped>
.site-header {
  position: fixed;
  inset: 0 0 auto 0;
  z-index: 100;
  height: var(--header-h);
  background: var(--c-paper);
  border-bottom: 1px solid transparent;
  transition: border-color 0.2s, background-color 0.2s;
}
.site-header.is-scrolled { background: rgba(246, 246, 243, 0.97); border-bottom-color: var(--c-ink); }
.header-spacer { height: var(--header-h); }

.bar {
  display: flex;
  align-items: center;
  gap: 32px;
  height: 100%;
  max-width: var(--wide-w);
  margin: 0 auto;
  padding: 0 var(--gutter);
}
.logo { flex: none; }
.logo img { display: block; width: 150px; height: 42px; }

.pc-nav { flex: 1; }
.pc-nav ul { display: flex; gap: 2px; }
.pc-item { position: relative; }
.pc-link {
  position: relative;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: var(--header-h);
  padding: 0 14px;
  font-size: 16px;
  font-weight: 500;
  color: var(--c-text-2);
  transition: color 0.15s;
}
.pc-link:hover, .pc-item:focus-within .pc-link { color: var(--c-ink); }
/* 当前栏目：底边一段墨线 + 站点 */
.pc-link.active { color: var(--c-ink); font-weight: 700; }
.pc-link.active::after {
  content: '';
  position: absolute;
  left: 14px;
  right: 14px;
  bottom: -1px;
  height: 5px;
  background: var(--c-ink);
}
.caret { width: 10px; height: 6px; fill: none; stroke: currentColor; stroke-width: 1.6; }

/* 下拉：一段竖向线路，选项是沿线站点 */
.dropdown {
  position: absolute;
  top: calc(100% - 1px);
  left: 0;
  min-width: 260px;
  padding: 10px 0;
  background: var(--c-surface);
  border: 1.5px solid var(--c-ink);
  box-shadow: 0 16px 32px -12px rgba(21, 23, 28, 0.28);
  opacity: 0;
  visibility: hidden;
  transform: translateY(-4px);
  transition: opacity 0.16s var(--ease-out), transform 0.16s var(--ease-out), visibility 0.16s;
}
.pc-item:hover .dropdown, .pc-item:focus-within .dropdown { opacity: 1; visibility: visible; transform: none; }
.dropdown a {
  position: relative;
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 9px 20px 9px 18px;
  font-size: 15px;
  line-height: 1.45;
  color: var(--c-ink);
  white-space: nowrap;
}
.dropdown a::before {
  content: '';
  position: absolute;
  left: 25px;
  top: 0;
  bottom: 0;
  width: 3px;
  margin-left: -1.5px;
  background: #c9cbc5;
}
.dropdown a:first-child::before { top: 50%; }
.dropdown a:last-child::before { bottom: 50%; }
.dd-stop {
  position: relative;
  z-index: 1;
  flex: none;
  width: 14px;
  height: 14px;
  background: #fff;
  border: 3px solid var(--c-ink);
  border-radius: 50%;
}
.dd-stop.has-line { border-color: var(--lc); }
.dropdown a:hover { background: var(--c-paper); }
.dropdown a:hover .dd-text, .dropdown a.router-link-exact-active .dd-text { text-decoration: underline; text-underline-offset: 4px; }
.dropdown a.router-link-exact-active .dd-stop { background: var(--c-ink); }
.dropdown a.router-link-exact-active .dd-stop.has-line { background: var(--lc); }

.right { display: flex; flex: none; align-items: center; gap: 20px; }
.price-link { font-size: 15px; font-weight: 600; color: var(--c-ink); text-decoration: underline; text-decoration-thickness: 1.5px; text-underline-offset: 5px; }
.price-link:hover, .price-link.active { text-decoration-thickness: 3px; }
.user-link {
  display: inline-flex;
  align-items: center;
  min-height: 40px;
  padding: 0 16px;
  font-size: 15px;
  font-weight: 600;
  color: var(--c-on-ink);
  background: var(--c-ink);
  border-radius: var(--radius-sm);
  white-space: nowrap;
  transition: background-color 0.15s;
}
.user-link:hover { background: var(--line-1); }

.menu-btn {
  display: none;
  flex-direction: column;
  justify-content: center;
  gap: 6px;
  width: 44px;
  height: 44px;
  margin-left: auto;
  padding: 0 10px;
  background: none;
  border: 0;
}
.menu-btn span { display: block; height: 3px; background: var(--c-ink); }

.mobile-menu {
  position: fixed;
  inset: 0;
  z-index: 200;
  display: flex;
  flex-direction: column;
  padding: 0 var(--gutter) calc(28px + env(safe-area-inset-bottom));
  background: var(--c-paper);
  transform: translateX(100%);
  visibility: hidden;
  transition: transform 0.32s var(--ease-out), visibility 0.32s;
  overflow-y: auto;
  overscroll-behavior: contain;
}
.mobile-menu.open { transform: none; visibility: visible; }
.m-top { display: flex; flex: none; align-items: center; justify-content: space-between; height: var(--header-h); border-bottom: 1px solid var(--c-ink); }
.m-top img { width: 129px; height: 36px; }
.close-btn { width: 44px; height: 44px; margin-right: -10px; padding: 12px; background: none; border: 0; }
.close-btn svg { width: 20px; height: 20px; stroke: var(--c-ink); stroke-width: 2.5; }
.m-route { position: relative; margin-top: 20px; }
.m-route::before {
  content: '';
  position: absolute;
  left: 8px;
  top: 26px;
  bottom: 26px;
  width: 5px;
  background: var(--c-ink);
}
.m-route li a {
  position: relative;
  display: flex;
  align-items: center;
  gap: 20px;
  min-height: 52px;
  padding-left: 0;
  font-size: 19px;
  font-weight: 600;
  color: var(--c-ink);
}
.m-route li a::before {
  content: '';
  position: relative;
  z-index: 1;
  flex: none;
  width: 21px;
  height: 21px;
  background: #fff;
  border: 4px solid var(--c-ink);
  border-radius: 50%;
}
.m-route li a.active::before { background: var(--c-ink); box-shadow: 0 0 0 4px var(--c-paper), 0 0 0 6px var(--c-ink); }
.m-phone { display: flex; flex-direction: column; margin-top: auto; padding-top: 28px; font-size: 14px; color: var(--c-text-2); }
.m-phone strong { font-size: 28px; font-weight: 700; color: var(--c-ink); }

@media (max-width: 1199px) {
  .bar { gap: 20px; }
  .pc-link { padding: 0 10px; font-size: 15px; }
  .pc-link.active::after { left: 10px; right: 10px; }
}
@media (max-width: 1023px) {
  .pc-nav, .right { display: none; }
  .menu-btn { display: flex; }
  .site-header { border-bottom-color: var(--c-ink); }
  .logo img { width: 129px; height: 36px; }
}
</style>
