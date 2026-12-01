<template>
  <Teleport to="body">
    <Transition name="modal">
      <div v-if="isOpen && backlogItem" class="modal-overlay" @click="close">
        <div
          class="modal-container"
          role="dialog"
          aria-modal="true"
          @click.stop
        >
          <div class="modal-header">
            <h3 class="modal-title">
              {{
                mode === "view"
                  ? t("purchaseOrder.viewTitle")
                  : t("purchaseOrder.createTitle")
              }}
            </h3>
            <button
              class="close-button"
              type="button"
              :aria-label="t('common.close')"
              @click="close"
            >
              <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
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
            <div class="item-summary">
              <div class="item-name">
                {{ translateProductName(backlogItem.item_name) }}
              </div>
              <div class="item-meta">
                <span class="mono">{{ backlogItem.item_sku }}</span>
                <span class="mono">{{ backlogItem.order_id }}</span>
                <span
                  >{{ t("purchaseOrder.shortage") }}: {{ shortage }}
                  {{ t("purchaseOrder.units") }}</span
                >
              </div>
            </div>

            <!-- View mode -->
            <template v-if="mode === 'view'">
              <div v-if="viewLoading" class="state-message">
                {{ t("purchaseOrder.loading") }}
              </div>
              <div v-else-if="viewError" class="error-message">
                {{ viewError }}
              </div>
              <div v-else-if="purchaseOrder" class="info-grid">
                <div class="info-item">
                  <div class="info-label">{{ t("purchaseOrder.poId") }}</div>
                  <div class="info-value mono">{{ purchaseOrder.id }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t("purchaseOrder.status") }}</div>
                  <div class="info-value">
                    <span class="badge">{{ purchaseOrder.status }}</span>
                  </div>
                </div>
                <div class="info-item">
                  <div class="info-label">
                    {{ t("purchaseOrder.supplierName") }}
                  </div>
                  <div class="info-value">
                    {{ purchaseOrder.supplier_name }}
                  </div>
                </div>
                <div class="info-item">
                  <div class="info-label">
                    {{ t("purchaseOrder.quantity") }}
                  </div>
                  <div class="info-value">{{ purchaseOrder.quantity }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">
                    {{ t("purchaseOrder.unitCost") }}
                  </div>
                  <div class="info-value">
                    {{ formatMoney(purchaseOrder.unit_cost) }}
                  </div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t("purchaseOrder.total") }}</div>
                  <div class="info-value">
                    {{
                      formatMoney(
                        purchaseOrder.quantity * purchaseOrder.unit_cost,
                      )
                    }}
                  </div>
                </div>
                <div class="info-item">
                  <div class="info-label">
                    {{ t("purchaseOrder.expectedDeliveryDate") }}
                  </div>
                  <div class="info-value">
                    {{ formatDate(purchaseOrder.expected_delivery_date) }}
                  </div>
                </div>
                <div class="info-item">
                  <div class="info-label">
                    {{ t("purchaseOrder.createdDate") }}
                  </div>
                  <div class="info-value">
                    {{ formatDate(purchaseOrder.created_date) }}
                  </div>
                </div>
                <div v-if="purchaseOrder.notes" class="info-item full">
                  <div class="info-label">{{ t("purchaseOrder.notes") }}</div>
                  <div class="info-value">{{ purchaseOrder.notes }}</div>
                </div>
              </div>
            </template>

            <!-- Create mode -->
            <form
              v-else
              id="po-form"
              class="po-form"
              novalidate
              @submit.prevent="submit"
            >
              <div class="form-field full">
                <label for="po-supplier">{{
                  t("purchaseOrder.supplierName")
                }}</label>
                <input
                  id="po-supplier"
                  v-model.trim="form.supplier_name"
                  type="text"
                  maxlength="200"
                />
                <div v-if="errors.supplier_name" class="field-error">
                  {{ errors.supplier_name }}
                </div>
              </div>
              <div class="form-field">
                <label for="po-quantity">{{
                  t("purchaseOrder.quantity")
                }}</label>
                <input
                  id="po-quantity"
                  v-model="form.quantity"
                  type="number"
                  min="1"
                  step="1"
                />
                <div v-if="errors.quantity" class="field-error">
                  {{ errors.quantity }}
                </div>
              </div>
              <div class="form-field">
                <label for="po-cost">{{ t("purchaseOrder.unitCost") }}</label>
                <input
                  id="po-cost"
                  v-model="form.unit_cost"
                  type="number"
                  min="0"
                  step="0.01"
                />
                <div v-if="errors.unit_cost" class="field-error">
                  {{ errors.unit_cost }}
                </div>
              </div>
              <div class="form-field">
                <label for="po-date">{{
                  t("purchaseOrder.expectedDeliveryDate")
                }}</label>
                <input
                  id="po-date"
                  v-model="form.expected_delivery_date"
                  type="date"
                  :min="todayString"
                />
                <div v-if="errors.expected_delivery_date" class="field-error">
                  {{ errors.expected_delivery_date }}
                </div>
              </div>
              <div class="form-field total-field">
                <label>{{ t("purchaseOrder.total") }}</label>
                <div class="total-value">{{ formatMoney(total) }}</div>
              </div>
              <div class="form-field full">
                <label for="po-notes">{{ t("purchaseOrder.notes") }}</label>
                <textarea
                  id="po-notes"
                  v-model="form.notes"
                  rows="3"
                  maxlength="1000"
                ></textarea>
              </div>
              <div v-if="submitError" class="error-message full">
                {{ submitError }}
              </div>
            </form>
          </div>

          <div class="modal-footer">
            <button type="button" class="btn-secondary" @click="close">
              {{ t("common.close") }}
            </button>
            <button
              v-if="mode !== 'view'"
              type="submit"
              form="po-form"
              class="btn-primary"
              :disabled="submitting"
            >
              {{
                submitting
                  ? t("purchaseOrder.submitting")
                  : t("purchaseOrder.submit")
              }}
            </button>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script>
import { ref, reactive, computed, watch } from "vue";
import { api } from "../api";
import { useI18n } from "../composables/useI18n";

const pad = (n) => String(n).padStart(2, "0");
const localDateString = (d) =>
  `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;

export default {
  name: "PurchaseOrderModal",
  props: {
    isOpen: { type: Boolean, default: false },
    backlogItem: { type: Object, default: null },
    mode: { type: String, default: "create" },
  },
  emits: ["close", "po-created"],
  setup(props, { emit }) {
    const { t, translateProductName } = useI18n();

    const form = reactive({
      supplier_name: "",
      quantity: 1,
      unit_cost: "",
      expected_delivery_date: "",
      notes: "",
    });
    const errors = reactive({});
    const submitting = ref(false);
    const submitError = ref(null);

    const purchaseOrder = ref(null);
    const viewLoading = ref(false);
    const viewError = ref(null);

    const todayString = ref(localDateString(new Date()));

    const shortage = computed(() => {
      if (!props.backlogItem) return 0;
      return Math.max(
        0,
        props.backlogItem.quantity_needed -
          props.backlogItem.quantity_available,
      );
    });

    const total = computed(() => {
      const q = Number(form.quantity);
      const c = Number(form.unit_cost);
      if (!Number.isFinite(q) || !Number.isFinite(c) || q < 0 || c < 0)
        return 0;
      return q * c;
    });

    const formatMoney = (value) => {
      const n = Number(value);
      if (!Number.isFinite(n)) return "-";
      return n.toLocaleString("en-US", { style: "currency", currency: "USD" });
    };

    const formatDate = (value) => {
      if (!value) return "-";
      // Date-only strings (YYYY-MM-DD) parse as UTC; treat them as local dates instead
      const d = new Date(
        /^\d{4}-\d{2}-\d{2}$/.test(value) ? `${value}T00:00:00` : value,
      );
      if (isNaN(d.getTime())) return value;
      return d.toLocaleDateString("en-US", {
        year: "numeric",
        month: "long",
        day: "numeric",
      });
    };

    const resetForm = () => {
      form.supplier_name = "";
      form.quantity = shortage.value >= 1 ? shortage.value : 1;
      form.unit_cost = "";
      form.expected_delivery_date = "";
      form.notes = "";
      Object.keys(errors).forEach((k) => delete errors[k]);
      submitError.value = null;
      submitting.value = false;
      todayString.value = localDateString(new Date());
    };

    const loadPO = async () => {
      purchaseOrder.value = null;
      viewError.value = null;
      viewLoading.value = true;
      try {
        purchaseOrder.value = await api.getPurchaseOrderByBacklogItem(
          props.backlogItem.id,
        );
      } catch (err) {
        console.error("Failed to load purchase order:", err);
        viewError.value =
          err.response?.data?.detail &&
          typeof err.response.data.detail === "string"
            ? err.response.data.detail
            : t("purchaseOrder.loadFailed");
      } finally {
        viewLoading.value = false;
      }
    };

    watch(
      () => [props.isOpen, props.backlogItem, props.mode],
      ([open, item, mode]) => {
        if (!open || !item) return;
        if (mode === "view") {
          loadPO();
        } else {
          resetForm();
        }
      },
      { immediate: true },
    );

    const validate = () => {
      Object.keys(errors).forEach((k) => delete errors[k]);
      if (!form.supplier_name)
        errors.supplier_name = t("purchaseOrder.errors.supplierRequired");
      const q = Number(form.quantity);
      if (form.quantity === "" || !Number.isInteger(q) || q < 1) {
        errors.quantity = t("purchaseOrder.errors.quantityInvalid");
      }
      const c = Number(form.unit_cost);
      if (form.unit_cost === "" || !Number.isFinite(c) || c <= 0) {
        errors.unit_cost = t("purchaseOrder.errors.unitCostInvalid");
      }
      if (!form.expected_delivery_date) {
        errors.expected_delivery_date = t("purchaseOrder.errors.dateRequired");
      } else {
        const d = new Date(`${form.expected_delivery_date}T00:00:00`);
        if (
          isNaN(d.getTime()) ||
          form.expected_delivery_date < localDateString(new Date())
        ) {
          errors.expected_delivery_date = t("purchaseOrder.errors.datePast");
        }
      }
      return Object.keys(errors).length === 0;
    };

    const extractError = (err) => {
      const detail = err.response?.data?.detail;
      if (typeof detail === "string") return detail;
      if (Array.isArray(detail)) {
        return (
          detail
            .map((d) => d.msg)
            .filter(Boolean)
            .join("; ") || t("purchaseOrder.createFailed")
        );
      }
      return t("purchaseOrder.createFailed");
    };

    const submit = async () => {
      if (submitting.value || !validate()) return;
      submitting.value = true;
      submitError.value = null;
      try {
        const po = await api.createPurchaseOrder({
          backlog_item_id: props.backlogItem.id,
          supplier_name: form.supplier_name,
          quantity: Number(form.quantity),
          unit_cost: Number(form.unit_cost),
          expected_delivery_date: form.expected_delivery_date,
          notes: form.notes.trim() || null,
        });
        emit("po-created", po);
      } catch (err) {
        console.error("Failed to create purchase order:", err);
        submitError.value = extractError(err);
      } finally {
        submitting.value = false;
      }
    };

    const close = () => emit("close");

    return {
      t,
      translateProductName,
      form,
      errors,
      submitting,
      submitError,
      purchaseOrder,
      viewLoading,
      viewError,
      todayString,
      shortage,
      total,
      formatMoney,
      formatDate,
      submit,
      close,
    };
  },
};
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  inset: 0;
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
  max-width: 640px;
  width: 100%;
  max-height: 90vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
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
  padding: 1.5rem 2rem;
}

.item-summary {
  padding-bottom: 1rem;
  margin-bottom: 1.25rem;
  border-bottom: 1px solid #e2e8f0;
}

.item-name {
  font-size: 1.125rem;
  font-weight: 700;
  color: #0f172a;
  margin-bottom: 0.375rem;
}

.item-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 0.25rem 1rem;
  font-size: 0.813rem;
  color: #64748b;
}

.mono {
  font-family: "Monaco", "Courier New", monospace;
}

.po-form,
.info-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 1rem 1.5rem;
}

.full {
  grid-column: 1 / -1;
}

.form-field {
  display: flex;
  flex-direction: column;
  gap: 0.375rem;
}

.form-field label,
.info-label {
  font-size: 0.813rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: #64748b;
}

.form-field input,
.form-field textarea {
  padding: 0.5rem 0.75rem;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  font-size: 0.938rem;
  font-family: inherit;
  color: #0f172a;
  background: white;
}

.form-field input:focus,
.form-field textarea:focus {
  outline: none;
  border-color: #2563eb;
  box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.12);
}

.form-field textarea {
  resize: vertical;
}

.total-value {
  font-size: 1.5rem;
  font-weight: 700;
  color: #0f172a;
  padding-top: 0.125rem;
}

.field-error {
  font-size: 0.813rem;
  color: #dc2626;
}

.error-message {
  padding: 0.75rem 1rem;
  background: #fef2f2;
  border: 1px solid #fecaca;
  border-radius: 8px;
  color: #991b1b;
  font-size: 0.875rem;
}

.state-message {
  padding: 1.5rem;
  text-align: center;
  color: #64748b;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 0.375rem;
}

.info-value {
  font-size: 0.938rem;
  font-weight: 500;
  color: #0f172a;
  overflow-wrap: anywhere;
}

.badge {
  display: inline-block;
  padding: 0.25rem 0.625rem;
  border-radius: 6px;
  background: #dbeafe;
  color: #1e40af;
  font-size: 0.813rem;
  font-weight: 600;
}

.modal-footer {
  padding: 1.25rem 1.5rem;
  border-top: 1px solid #e2e8f0;
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
}

.btn-secondary,
.btn-primary {
  padding: 0.625rem 1.25rem;
  border-radius: 8px;
  font-weight: 500;
  font-size: 0.875rem;
  cursor: pointer;
  transition: all 0.15s ease;
  font-family: inherit;
}

.btn-secondary {
  background: #f1f5f9;
  border: 1px solid #e2e8f0;
  color: #334155;
}

.btn-secondary:hover {
  background: #e2e8f0;
  border-color: #cbd5e1;
}

.btn-primary {
  background: #2563eb;
  border: 1px solid #2563eb;
  color: white;
}

.btn-primary:hover:not(:disabled) {
  background: #1d4ed8;
}

.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.2s ease;
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}

@media (max-width: 560px) {
  .po-form,
  .info-grid {
    grid-template-columns: 1fr;
  }
}
</style>
