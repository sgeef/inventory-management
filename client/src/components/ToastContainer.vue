<script setup>
import { useToast } from "../composables/useToast";
import { useI18n } from "../composables/useI18n";

const { toasts, dismiss } = useToast();
const { t } = useI18n();
</script>

<template>
  <div
    class="toast-region"
    role="status"
    aria-live="polite"
    aria-atomic="false"
  >
    <div v-for="toast in toasts" :key="toast.id" :class="['toast', toast.type]">
      <span class="toast-message">{{ toast.message }}</span>
      <button
        type="button"
        class="toast-close"
        :aria-label="t('toast.dismiss')"
        @click="dismiss(toast.id)"
      >
        <svg
          viewBox="0 0 20 20"
          fill="currentColor"
          aria-hidden="true"
          width="16"
          height="16"
        >
          <path
            fill-rule="evenodd"
            d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z"
            clip-rule="evenodd"
          />
        </svg>
      </button>
    </div>
  </div>
</template>

<style scoped>
.toast-region {
  position: fixed;
  right: 1rem;
  bottom: 1rem;
  z-index: 1000;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  max-width: 360px;
  pointer-events: none;
}

.toast {
  display: flex;
  align-items: flex-start;
  gap: 0.75rem;
  padding: 0.75rem 1rem;
  background: #ffffff;
  color: #0f172a;
  border: 1px solid #e2e8f0;
  border-left-width: 4px;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(15, 23, 42, 0.12);
  font-size: 0.875rem;
  pointer-events: auto;
}

.toast.success {
  border-left-color: #10b981;
}
.toast.error {
  border-left-color: #ef4444;
}
.toast.info {
  border-left-color: #3b82f6;
}

.toast-message {
  flex: 1;
}

.toast-close {
  flex-shrink: 0;
  background: none;
  border: none;
  padding: 2px;
  color: #64748b;
  cursor: pointer;
  border-radius: 4px;
}

.toast-close:hover {
  color: #0f172a;
}
</style>
