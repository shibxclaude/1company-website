<script setup>
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user.js'

const user = useUserStore()
const router = useRouter()
function logout() {
  user.logout()
  router.replace('/')
}
</script>

<template>
  <div class="user-nav">
    <h1 class="hello display">{{ user.user ? `您好，${user.user.nickname || user.user.phone}` : '用户中心' }}</h1>
    <nav aria-label="用户中心">
      <RouterLink to="/user/orders">我的订单</RouterLink>
      <button v-if="user.loggedIn" type="button" @click="logout">退出登录</button>
    </nav>
  </div>
</template>

<style scoped>
.user-nav {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  flex-wrap: wrap;
  gap: 12px 24px;
  margin-bottom: 28px;
  padding-bottom: 14px;
  border-bottom: var(--stroke-line) solid var(--c-ink);
}
.hello { font-size: var(--fs-2xl); line-height: 1.2; overflow-wrap: anywhere; }
nav { display: flex; gap: 20px; align-items: center; font-size: 15px; }
nav a { font-weight: 600; color: var(--c-ink); text-decoration: underline; text-underline-offset: 4px; }
nav button { min-height: 40px; padding: 0; font-size: 15px; color: var(--c-text-2); background: none; border: 0; }
nav button:hover { color: var(--c-danger); }
</style>
