<script setup>
defineProps({ title: { type: String, required: true } })
</script>

<template>
  <div class="auth-page">
    <div class="auth-card">
      <h1>{{ title }}</h1>
      <slot />
    </div>
  </div>
</template>

<style scoped>
.auth-page { padding: var(--page-top) var(--gutter) 0; }
.auth-card {
  max-width: 420px;
  margin: 0 auto;
  padding: 30px 32px;
  background: var(--c-panel);
  border: 1px solid var(--c-line);
  border-radius: var(--radius);
}
h1 { margin-bottom: 20px; font-size: var(--fs-xl); }
:slotted(.field) { display: block; margin-bottom: 14px; }
:slotted(.field > span) { display: block; margin-bottom: 6px; font-size: 14px; color: var(--c-text-2); }
:slotted(.field input) {
  width: 100%;
  height: 44px;
  padding: 0 12px;
  font-size: 16px;
  border: 1px solid var(--c-field-line);
  border-radius: var(--radius-sm);
}
:slotted(.field input:focus) { border-color: var(--c-brand); }
:slotted(.field > .code-row) { display: flex; gap: 10px; }
:slotted(.code-row button) {
  flex: none;
  width: 120px;
  font-size: 14px;
  font-weight: 500;
  background: var(--c-raise);
  border: 1px solid var(--c-line-2);
  border-radius: var(--radius-sm);
}
:slotted(.code-row button:disabled) { color: var(--c-text-3); border-color: var(--c-line-2); cursor: not-allowed; }
:slotted(.submit) { width: 100%; height: 48px; margin-top: 6px; font-size: 16px; font-weight: 500; color: var(--c-on-brand); background: var(--c-brand); border: 0; border-radius: var(--radius-sm); }
:slotted(.submit:disabled) { background: var(--c-line-2); }
:slotted(.err) { margin-bottom: 10px; padding: 8px 12px; font-size: 13px; color: var(--c-danger); background: var(--c-danger-soft); border-radius: var(--radius-sm); }
:slotted(.mock-hint) { margin: -6px 0 12px; font-size: 13px; color: var(--c-warn); }
:slotted(.links) { display: flex; justify-content: space-between; margin-top: 16px; font-size: 14px; }
:slotted(.links a) { color: var(--c-brand); }
@media (max-width: 480px) { .auth-card { padding: 24px 18px; } }
</style>
