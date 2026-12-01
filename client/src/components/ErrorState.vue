<script setup>
import { useI18n } from '../composables/useI18n'

defineProps({
  message: { type: String, default: '' }
})
defineEmits(['retry'])

const { t } = useI18n()
</script>

<template>
  <div class="error-state" role="alert">
    <p class="error-message">{{ message || t('common.loadError') }}</p>
    <button type="button" class="retry-btn" @click="$emit('retry')">{{ t('common.retry') }}</button>
  </div>
</template>

<style scoped>
.error-state {
  padding: 2rem;
  text-align: center;
  color: #991b1b;
}

.error-message {
  margin: 0 0 1rem;
}

.retry-btn {
  background: #0f172a;
  color: #fff;
  border: 1px solid #0f172a;
  border-radius: 6px;
  padding: 0.5rem 1rem;
  font-size: 0.875rem;
  cursor: pointer;
}

.retry-btn:hover {
  background: #1e293b;
}

.retry-btn:focus-visible {
  outline: 2px solid #3b82f6;
  outline-offset: 2px;
}
</style>
