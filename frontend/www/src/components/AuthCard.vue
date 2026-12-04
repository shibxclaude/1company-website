<script setup>
defineProps({ title: { type: String, required: true } })
</script>

<template>
  <div class="auth-page">
    <div class="auth-card">
      <h1 class="display">{{ title }}</h1>
      <slot />
    </div>
  </div>
</template>

<style scoped>
.auth-page { padding: 56px var(--gutter) 96px; }
.auth-card {
  max-width: 440px;
  margin: 0 auto;
  padding: 32px 32px 28px;
  background: var(--c-surface);
  border: 1.5px solid var(--c-ink);
  border-top-width: var(--stroke-trunk);
}
h1 { margin-bottom: 24px; font-size: var(--fs-2xl); }
:slotted(form) { display: flex; flex-direction: column; gap: 16px; }
:slotted(.code-row) { display: flex; gap: 10px; }
:slotted(.code-row .input) { flex: 1; min-width: 0; }
:slotted(.code-row button) { flex: none; width: 128px; }
:slotted(.mock-hint) { font-size: 13px; color: var(--c-warn); }
:slotted(.tip) { font-size: 13px; color: var(--c-text-3); }
:slotted(.links) { display: flex; justify-content: space-between; margin-top: 20px; font-size: 15px; }
:slotted(.links a) { color: var(--c-link); text-decoration: underline; text-underline-offset: 4px; }
@media (max-width: 480px) { .auth-page { padding: 32px 16px 64px; } .auth-card { padding: 24px 18px; } }
</style>
