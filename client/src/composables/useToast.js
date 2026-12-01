import { ref } from "vue";

// Shared toast state (singleton). Render with <ToastContainer />.
const toasts = ref([]);
let nextId = 1;

const dismiss = (id) => {
  toasts.value = toasts.value.filter((toast) => toast.id !== id);
};

const show = (message, { type = "info", duration = 5000 } = {}) => {
  const id = nextId++;
  toasts.value = [...toasts.value, { id, message, type }];
  if (duration > 0) setTimeout(() => dismiss(id), duration);
  return id;
};

export function useToast() {
  return {
    toasts,
    show,
    dismiss,
    success: (message, options) =>
      show(message, { ...options, type: "success" }),
    error: (message, options) =>
      show(message, { duration: 8000, ...options, type: "error" }),
    info: (message, options) => show(message, { ...options, type: "info" }),
  };
}
