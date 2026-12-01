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

    <div v-if="loading && !recommendation" class="loading">{{ t('common.loading') }}</div>
    <div v-else-if="error" class="error">{{ error }}</div>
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
            type="button"
            class="place-order-btn"
            :disabled="items.length === 0 || placing || pending"
            @click="placeOrder"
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
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'

export default {
  name: 'Restocking',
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
        error.value = t('restocking.loadError') + ': ' + (err.response?.data?.detail || err.message)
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

    const placeOrder = async () => {
      if (items.value.length === 0 || placing.value || pending.value) return
      try {
        placing.value = true
        orderError.value = null
        orderResult.value = null
        orderResult.value = await api.placeRestockOrder(recommendation.value.budget)
      } catch (err) {
        const detail = err.response?.data?.detail
        orderError.value = typeof detail === 'string'
          ? detail
          : t('restocking.orderError') + ': ' + err.message
      } finally {
        placing.value = false
      }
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
</style>
