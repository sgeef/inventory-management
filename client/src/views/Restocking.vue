<template>
  <div class="restocking">
    <div class="page-header">
      <h2>{{ t('restocking.title') }}</h2>
      <p>{{ t('restocking.description') }}</p>
    </div>

    <div class="card budget-card">
      <div class="card-header">
        <h3 class="card-title">{{ t('restocking.budgetTitle') }}</h3>
        <span class="budget-value">{{ currencySymbol }}{{ budget.toLocaleString() }}</span>
      </div>
      <input
        v-model.number="budget"
        class="budget-slider"
        type="range"
        min="0"
        max="50000"
        step="500"
        :aria-label="t('restocking.budgetLabel')"
        @input="onBudgetInput"
      />
      <div class="slider-scale">
        <span>{{ currencySymbol }}0</span>
        <span>{{ currencySymbol }}50,000</span>
      </div>
    </div>

    <div v-if="orderResult" class="banner banner-success" role="status">
      <div>
        <strong>{{ t('restocking.confirmation.title') }}</strong>
        <span>
          {{ t('restocking.confirmation.orderNumber') }}: {{ orderResult.order_number }}
          &middot;
          {{ t('restocking.confirmation.expectedDelivery') }}: {{ formatDate(orderResult.expected_delivery) }}
        </span>
      </div>
      <router-link to="/orders" class="banner-link">{{ t('restocking.confirmation.viewOrders') }}</router-link>
    </div>
    <div v-if="orderError" class="banner banner-error" role="alert">{{ orderError }}</div>

    <div v-if="confirmOpen" class="confirm-backdrop" @click.self="closeConfirm">
      <div
        ref="confirmDialog"
        class="confirm-dialog"
        role="dialog"
        aria-modal="true"
        aria-labelledby="restock-confirm-title"
        tabindex="-1"
        @keydown.esc.stop="closeConfirm"
        @keydown.tab="trapFocus"
      >
        <h3 id="restock-confirm-title">{{ t('restocking.confirmOrder.title') }}</h3>
        <p>{{ t('restocking.confirmOrder.message') }}</p>
        <dl class="confirm-summary">
          <div>
            <dt>{{ t('restocking.confirmOrder.lineItems') }}</dt>
            <dd>{{ items.length }}</dd>
          </div>
          <div>
            <dt>{{ t('restocking.confirmOrder.total') }}</dt>
            <dd>{{ currencySymbol }}{{ formatMoney(totalCost) }}</dd>
          </div>
        </dl>
        <div class="confirm-actions">
          <button type="button" class="confirm-cancel" @click="closeConfirm">{{ t('common.cancel') }}</button>
          <button type="button" class="place-order-btn" :disabled="placing || pending" @click="confirmOrder">
            {{ placing ? t('restocking.placing') : t('restocking.confirmOrder.confirm') }}
          </button>
        </div>
      </div>
    </div>

    <div v-if="loading && !recommendation" class="loading">{{ t('common.loading') }}</div>
    <ErrorState v-else-if="error" @retry="loadRecommendations" />
    <div v-else>
      <div class="stats-grid">
        <div class="stat-card info">
          <div class="stat-label">{{ t('restocking.stats.budget') }}</div>
          <div class="stat-value">{{ currencySymbol }}{{ budget.toLocaleString() }}</div>
        </div>
        <div class="stat-card success">
          <div class="stat-label">{{ t('restocking.stats.plannedCost') }}</div>
          <div class="stat-value">{{ currencySymbol }}{{ formatMoney(totalCost) }}</div>
        </div>
        <div class="stat-card warning">
          <div class="stat-label">{{ t('restocking.stats.remainingBudget') }}</div>
          <div class="stat-value">{{ currencySymbol }}{{ formatMoney(remainingBudget) }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('restocking.stats.maxLeadTime') }}</div>
          <div class="stat-value">{{ t('restocking.days', { count: leadTimeDays }) }}</div>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('restocking.recommendations') }} ({{ items.length }})</h3>
          <button
            ref="placeBtn"
            type="button"
            class="place-order-btn"
            :disabled="items.length === 0 || placing || pending"
            @click="openConfirm"
          >
            {{ placing ? t('restocking.placing') : t('restocking.placeOrder') }}
          </button>
        </div>

        <div v-if="items.length === 0" class="empty-state">{{ t('restocking.empty') }}</div>
        <div v-else class="table-container">
          <table>
            <thead>
              <tr>
                <th>{{ t('restocking.table.sku') }}</th>
                <th>{{ t('restocking.table.item') }}</th>
                <th>{{ t('restocking.table.trend') }}</th>
                <th class="num">{{ t('restocking.table.demandGap') }}</th>
                <th class="num">{{ t('restocking.table.quantity') }}</th>
                <th class="num">{{ t('restocking.table.unitCost') }}</th>
                <th class="num">{{ t('restocking.table.lineTotal') }}</th>
                <th class="num">{{ t('restocking.table.leadTime') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in items" :key="item.sku">
                <td><strong>{{ item.sku }}</strong></td>
                <td>{{ translateProductName(item.name) }}</td>
                <td>
                  <span :class="['badge', item.trend]">{{ t(`trends.${item.trend}`) }}</span>
                </td>
                <td class="num">{{ demandGap(item) }}</td>
                <td class="num">{{ item.quantity.toLocaleString() }}</td>
                <td class="num">{{ currencySymbol }}{{ formatMoney(item.unit_cost) }}</td>
                <td class="num"><strong>{{ currencySymbol }}{{ formatMoney(item.line_total) }}</strong></td>
                <td class="num">{{ t('restocking.days', { count: item.lead_time_days }) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import ErrorState from '../components/ErrorState.vue'
import { ref, computed, nextTick, onMounted, onUnmounted } from 'vue'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'
import { extractError } from '../utils/errors'

export default {
  name: 'Restocking',
  components: { ErrorState },
  setup() {
    const { t, currentCurrency, currentLocale, translateProductName } = useI18n()

    const currencySymbol = computed(() => {
      return currentCurrency.value === 'JPY' ? '¥' : '$'
    })

    const budget = ref(10000)
    const loading = ref(true)
    const error = ref(null)
    const placing = ref(false)
    // True while the slider has moved but the matching plan hasn't loaded yet
    const pending = ref(false)
    const orderError = ref(null)
    const orderResult = ref(null)
    const recommendation = ref(null)
    const confirmOpen = ref(false)
    const placeBtn = ref(null)
    const confirmDialog = ref(null)

    let debounceTimer = null
    let requestId = 0

    const items = computed(() => recommendation.value?.items ?? [])
    const totalCost = computed(() => recommendation.value?.total_cost ?? 0)
    const remainingBudget = computed(() => recommendation.value?.remaining_budget ?? budget.value)
    const leadTimeDays = computed(() => recommendation.value?.lead_time_days ?? 0)

    const loadRecommendations = async () => {
      const current = ++requestId
      try {
        loading.value = true
        error.value = null
        const data = await api.getRestockRecommendations(budget.value)
        if (current !== requestId) return
        recommendation.value = data
      } catch (err) {
        if (current !== requestId) return
        console.error('Failed to load restock recommendations:', err)
        error.value = extractError(err, t('restocking.loadError'), t('common.networkError'))
      } finally {
        if (current === requestId) {
          loading.value = false
          pending.value = false
        }
      }
    }

    const onBudgetInput = () => {
      pending.value = true
      orderResult.value = null
      orderError.value = null
      clearTimeout(debounceTimer)
      debounceTimer = setTimeout(loadRecommendations, 250)
    }

    const openConfirm = async () => {
      if (items.value.length === 0 || placing.value || pending.value) return
      confirmOpen.value = true
      await nextTick()
      confirmDialog.value?.focus()
    }

    const closeConfirm = async () => {
      if (placing.value) return
      confirmOpen.value = false
      await nextTick()
      placeBtn.value?.focus()
    }

    const trapFocus = (e) => {
      const focusable = confirmDialog.value?.querySelectorAll('button:not([disabled])')
      if (!focusable || focusable.length === 0) return
      const first = focusable[0]
      const last = focusable[focusable.length - 1]
      if (e.shiftKey && (document.activeElement === first || document.activeElement === confirmDialog.value)) {
        e.preventDefault()
        last.focus()
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault()
        first.focus()
      }
    }

    const placeOrder = async () => {
      if (items.value.length === 0 || placing.value || pending.value) return
      try {
        placing.value = true
        orderError.value = null
        orderResult.value = null
        orderResult.value = await api.placeRestockOrder(recommendation.value.budget)
      } catch (err) {
        console.error('Failed to place restock order:', err)
        orderError.value = extractError(err, t('restocking.orderError'), t('common.networkError'))
      } finally {
        placing.value = false
      }
    }

    const confirmOrder = async () => {
      await placeOrder()
      confirmOpen.value = false
      await nextTick()
      placeBtn.value?.focus()
    }

    const demandGap = (item) => item.forecasted_demand - item.current_demand

    const formatMoney = (value) => Number(value || 0).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })

    const formatDate = (dateString) => {
      const date = new Date(dateString)
      if (isNaN(date.getTime())) return dateString
      const locale = currentLocale.value === 'ja' ? 'ja-JP' : 'en-US'
      return date.toLocaleDateString(locale, { year: 'numeric', month: 'short', day: 'numeric' })
    }

    onMounted(loadRecommendations)
    onUnmounted(() => {
      clearTimeout(debounceTimer)
      requestId++
    })

    return {
      loadRecommendations,
      t,
      formatMoney,
      currencySymbol,
      budget,
      loading,
      error,
      placing,
      pending,
      recommendation,
      orderError,
      orderResult,
      items,
      totalCost,
      remainingBudget,
      leadTimeDays,
      onBudgetInput,
      placeOrder,
      openConfirm,
      closeConfirm,
      confirmOrder,
      trapFocus,
      confirmOpen,
      placeBtn,
      confirmDialog,
      demandGap,
      formatDate,
      translateProductName
    }
  }
}
</script>

<style scoped>
.budget-card {
  margin-bottom: 1.5rem;
}

.budget-value {
  font-size: 1.25rem;
  font-weight: 600;
  color: #0f172a;
}

.budget-slider {
  width: 100%;
  accent-color: #0f172a;
}

.slider-scale {
  display: flex;
  justify-content: space-between;
  font-size: 0.813rem;
  color: #64748b;
}

.num {
  text-align: right;
}

.place-order-btn {
  background: #0f172a;
  color: white;
  border: none;
  border-radius: 6px;
  padding: 0.5rem 1rem;
  font-weight: 500;
  cursor: pointer;
}

.place-order-btn:hover:not(:disabled) {
  background: #1e293b;
}

.place-order-btn:disabled {
  background: #cbd5e1;
  cursor: not-allowed;
}

.empty-state {
  padding: 2rem;
  text-align: center;
  color: #64748b;
}

.banner {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
  padding: 0.75rem 1rem;
  margin-bottom: 1.5rem;
  border-radius: 8px;
  border: 1px solid;
}

.banner > div {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.banner-success {
  background: #d1fae5;
  border-color: #6ee7b7;
  color: #065f46;
}

.banner-error {
  background: #fecaca;
  border-color: #fca5a5;
  color: #991b1b;
}

.banner-link {
  color: inherit;
  font-weight: 600;
  text-decoration: underline;
  white-space: nowrap;
}

.confirm-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(15, 23, 42, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.confirm-dialog {
  background: #fff;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  box-shadow: 0 10px 25px rgba(15, 23, 42, 0.2);
  padding: 1.5rem;
  width: min(420px, 90vw);
}

.confirm-dialog:focus {
  outline: none;
}

.confirm-dialog h3 {
  margin: 0 0 0.5rem;
  color: #0f172a;
}

.confirm-dialog p {
  margin: 0 0 1rem;
  color: #64748b;
  font-size: 0.875rem;
}

.confirm-summary {
  margin: 0 0 1.25rem;
  display: grid;
  gap: 0.5rem;
}

.confirm-summary > div {
  display: flex;
  justify-content: space-between;
  font-size: 0.938rem;
}

.confirm-summary dt {
  color: #64748b;
}

.confirm-summary dd {
  margin: 0;
  font-weight: 600;
  color: #0f172a;
}

.confirm-actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
}

.confirm-cancel {
  background: #fff;
  color: #0f172a;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
  padding: 0.5rem 1rem;
  font-size: 0.875rem;
  cursor: pointer;
}
</style>
