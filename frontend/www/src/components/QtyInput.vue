<script setup>
const model = defineModel({ type: Number, default: 1 })
const props = defineProps({
  min: { type: Number, default: 1 },
  max: { type: Number, default: 99 },
  label: { type: String, default: '数量' },
  disabled: { type: Boolean, default: false },
})

function set(v) {
  const n = Number.parseInt(v, 10)
  model.value = Number.isNaN(n) ? props.min : Math.min(props.max, Math.max(props.min, n))
}
</script>

<template>
  <span class="qty" :class="{ disabled }">
    <button type="button" :disabled="disabled || model <= min" :aria-label="`减少${label}`" @click="set(model - 1)">
      <svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2 6h8" /></svg>
    </button>
    <input
      type="number"
      inputmode="numeric"
      :min="min"
      :max="max"
      :value="model"
      :disabled="disabled"
      :aria-label="label"
      class="num"
      @change="set($event.target.value)"
    />
    <button type="button" :disabled="disabled || model >= max" :aria-label="`增加${label}`" @click="set(model + 1)">
      <svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2 6h8M6 2v8" /></svg>
    </button>
  </span>
</template>

<style scoped>
.qty { display: inline-flex; align-items: stretch; height: 40px; background: var(--c-surface); border: 1.5px solid #9a9ea6; border-radius: var(--radius-sm); overflow: hidden; }
.qty button { display: flex; align-items: center; justify-content: center; width: 40px; background: transparent; border: 0; }
.qty button:hover:not(:disabled) { background: var(--c-paper); }
.qty button svg { width: 12px; height: 12px; fill: none; stroke: var(--c-ink); stroke-width: 2; }
.qty button:disabled svg { stroke: #b4b7bd; }
.qty button:disabled { cursor: not-allowed; }
.qty input {
  width: 52px;
  font-size: 18px;
  font-weight: 600;
  text-align: center;
  background: transparent;
  border: 0;
  border-left: 1.5px solid #c9cbc5;
  border-right: 1.5px solid #c9cbc5;
  -moz-appearance: textfield;
}
.qty input::-webkit-outer-spin-button, .qty input::-webkit-inner-spin-button { -webkit-appearance: none; margin: 0; }
.qty.disabled { opacity: 0.5; }
</style>
