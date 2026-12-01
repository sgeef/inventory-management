<script setup>
import ErrorState from "./ErrorState.vue";
import { useI18n } from "../composables/useI18n";

// Wraps a data-driven region. Full loader only on the first load; on reloads
// the content stays visible, dimmed, with a small inline indicator.
defineProps({
  initialLoading: { type: Boolean, default: false },
  refreshing: { type: Boolean, default: false },
  error: { type: [Boolean, String], default: null },
});
defineEmits(["retry"]);

const { t } = useI18n();
</script>

<template>
  <div v-if="initialLoading" class="loading" role="status">
    {{ t("common.loading") }}
  </div>
  <ErrorState v-else-if="error" @retry="$emit('retry')" />
  <div v-else class="data-region" :aria-busy="refreshing ? 'true' : 'false'">
    <div v-if="refreshing" class="inline-loader" role="status">
      <span class="spinner" aria-hidden="true"></span>
      {{ t("common.updating") }}
    </div>
    <div :class="['data-region-content', { dimmed: refreshing }]">
      <slot />
    </div>
  </div>
</template>

<style scoped>
.data-region {
  position: relative;
}

.data-region-content {
  transition: opacity 0.15s ease;
}

.data-region-content.dimmed {
  opacity: 0.5;
  pointer-events: none;
}

.inline-loader {
  position: absolute;
  top: 0;
  right: 0;
  z-index: 5;
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.25rem 0.75rem;
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 999px;
  color: #64748b;
  font-size: 0.75rem;
}

.spinner {
  width: 12px;
  height: 12px;
  border: 2px solid #e2e8f0;
  border-top-color: #64748b;
  border-radius: 50%;
  animation: data-region-spin 0.8s linear infinite;
}

@keyframes data-region-spin {
  to {
    transform: rotate(360deg);
  }
}

@media (prefers-reduced-motion: reduce) {
  .spinner {
    animation-duration: 2s;
  }
}
</style>
