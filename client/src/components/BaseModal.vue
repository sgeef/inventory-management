<template>
  <Teleport to="body">
    <Transition name="modal">
      <div
        v-if="isOpen"
        class="modal-overlay"
        :class="`modal-${variant}`"
        @click.self="requestClose"
      >
        <div
          ref="dialogEl"
          class="modal-container"
          :class="containerClass"
          :style="{ maxWidth }"
          role="dialog"
          aria-modal="true"
          :aria-labelledby="titleId"
          tabindex="-1"
        >
          <div class="modal-header">
            <h3 :id="titleId" class="modal-title">
              <slot name="title" />
            </h3>
            <button
              type="button"
              class="close-button"
              :aria-label="t('common.close')"
              @click="requestClose"
            >
              <svg
                width="20"
                height="20"
                viewBox="0 0 20 20"
                fill="none"
                aria-hidden="true"
              >
                <path
                  d="M15 5L5 15M5 5L15 15"
                  stroke="currentColor"
                  stroke-width="2"
                  stroke-linecap="round"
                />
              </svg>
            </button>
          </div>

          <div class="modal-body">
            <slot />
          </div>

          <div v-if="$slots.footer" class="modal-footer">
            <slot name="footer" />
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script>
// Module-level stack so only the topmost open modal reacts to keys.
const openStack = [];
let uidCounter = 0;
</script>

<script setup>
import { ref, watch, nextTick, onBeforeUnmount } from "vue";
import { useI18n } from "../composables/useI18n";

const props = defineProps({
  isOpen: { type: Boolean, default: false },
  // 'default' matches the detail modals, 'large' matches the Tasks modal.
  variant: { type: String, default: "default" },
  maxWidth: { type: String, default: "700px" },
  containerClass: { type: [String, Array, Object], default: "" },
});
const emit = defineEmits(["close"]);

const { t } = useI18n();
const titleId = `modal-title-${++uidCounter}`;
const dialogEl = ref(null);
let previouslyFocused = null;
let listening = false;

const FOCUSABLE =
  'a[href], button:not([disabled]), input:not([disabled]):not([type="hidden"]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';

const getFocusable = () => {
  if (!dialogEl.value) return [];
  return Array.from(dialogEl.value.querySelectorAll(FOCUSABLE)).filter(
    (el) => el.getClientRects().length > 0,
  );
};

const requestClose = () => emit("close");

const onKeydown = (e) => {
  if (openStack[openStack.length - 1] !== titleId) return;
  if (e.key === "Escape") {
    e.preventDefault();
    e.stopPropagation();
    requestClose();
    return;
  }
  if (e.key !== "Tab") return;
  const focusable = getFocusable();
  if (focusable.length === 0) {
    e.preventDefault();
    dialogEl.value?.focus();
    return;
  }
  const first = focusable[0];
  const last = focusable[focusable.length - 1];
  const active = document.activeElement;
  const inside = dialogEl.value?.contains(active);
  if (
    e.shiftKey &&
    (active === first || active === dialogEl.value || !inside)
  ) {
    e.preventDefault();
    last.focus();
  } else if (!e.shiftKey && (active === last || !inside)) {
    e.preventDefault();
    first.focus();
  }
};

const activate = async () => {
  previouslyFocused = document.activeElement;
  openStack.push(titleId);
  if (!listening) {
    document.addEventListener("keydown", onKeydown, true);
    listening = true;
  }
  await nextTick();
  const focusable = getFocusable();
  (focusable[0] || dialogEl.value)?.focus();
};

const deactivate = () => {
  const idx = openStack.indexOf(titleId);
  if (idx !== -1) openStack.splice(idx, 1);
  if (listening) {
    document.removeEventListener("keydown", onKeydown, true);
    listening = false;
  }
  const target = previouslyFocused;
  previouslyFocused = null;
  if (
    target &&
    document.contains(target) &&
    typeof target.focus === "function"
  ) {
    target.focus();
  }
};

watch(
  () => props.isOpen,
  (open, wasOpen) => {
    if (open) activate();
    else if (wasOpen) deactivate();
  },
  { immediate: true },
);

onBeforeUnmount(() => {
  if (listening) deactivate();
});
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2000;
  padding: 1rem;
}

.modal-container {
  background: white;
  border-radius: 12px;
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.15);
  width: 100%;
  max-height: 90vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.modal-container:focus {
  outline: none;
}

.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1.5rem;
  border-bottom: 1px solid #e2e8f0;
}

.modal-title {
  font-size: 1.25rem;
  font-weight: 700;
  color: #0f172a;
  letter-spacing: -0.025em;
}

.close-button {
  background: none;
  border: none;
  color: #64748b;
  cursor: pointer;
  padding: 0.5rem;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 6px;
  transition: all 0.15s ease;
}

.close-button:hover {
  background: #f1f5f9;
  color: #0f172a;
}

.modal-body {
  flex: 1;
  overflow-y: auto;
  padding: 2rem;
}

.modal-footer {
  padding: 1.5rem;
  border-top: 1px solid #e2e8f0;
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
}

/* Large variant (Tasks modal) */
.modal-large {
  z-index: 1000;
}

.modal-large .modal-container {
  width: 90%;
  max-height: 85vh;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.modal-large .modal-header {
  padding: 1.5rem 2rem;
  border-bottom: 2px solid #e2e8f0;
}

.modal-large .modal-title {
  font-size: 1.5rem;
  font-weight: 600;
  letter-spacing: normal;
  margin: 0;
}

.modal-large .close-button {
  transition: all 0.2s ease;
}

.modal-large .modal-footer {
  padding: 1.5rem 2rem;
  border-top: 2px solid #e2e8f0;
  gap: 1rem;
}

.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.2s ease;
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}

.modal-enter-active .modal-container,
.modal-leave-active .modal-container {
  transition: transform 0.2s ease;
}

.modal-enter-from .modal-container,
.modal-leave-to .modal-container {
  transform: scale(0.95);
}

.modal-large.modal-enter-active,
.modal-large.modal-leave-active {
  transition: opacity 0.3s ease;
}

.modal-large.modal-enter-active .modal-container,
.modal-large.modal-leave-active .modal-container {
  transition: transform 0.3s ease;
}

.modal-large.modal-enter-from .modal-container,
.modal-large.modal-leave-to .modal-container {
  transform: scale(0.9);
}
</style>
