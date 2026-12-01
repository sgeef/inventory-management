<template>
  <div class="orders">
    <div class="page-header">
      <h2>{{ t('orders.title') }}</h2>
      <p>{{ t('orders.description') }}</p>
    </div>

    <div class="card submitted-card">
      <div class="card-header">
        <h3 class="card-title">{{ t('orders.submitted.title') }} ({{ submittedOrders.length }})</h3>
      </div>
      <div v-if="submittedError" class="error">{{ submittedError }}</div>
      <div v-else-if="submittedOrders.length === 0" class="empty-state">{{ t('orders.submitted.empty') }}</div>
      <div v-else class="table-container">
        <table>
          <thead>
            <tr>
              <th>{{ t('orders.submitted.orderNumber') }}</th>
              <th>{{ t('orders.submitted.submitted') }}</th>
              <th>{{ t('orders.submitted.items') }}</th>
              <th>{{ t('orders.submitted.total') }}</th>
              <th>{{ t('orders.submitted.leadTime') }}</th>
              <th>{{ t('orders.submitted.expectedDelivery') }}</th>
              <th>{{ t('orders.submitted.status') }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="order in submittedOrders" :key="order.id">
              <td><strong>{{ order.order_number }}</strong></td>
              <td>{{ formatDate(order.submitted_date) }}</td>
              <td>{{ order.items.length }}</td>
              <td><strong>{{ currencySymbol }}{{ formatMoney(order.total_cost) }}</strong></td>
              <td>{{ t('orders.submitted.days', { count: order.lead_time_days }) }}</td>
              <td>{{ formatDate(order.expected_delivery) }}</td>
              <td><span class="badge info">{{ t('orders.submitted.statusSubmitted') }}</span></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <DataRegion :initial-loading="initialLoading" :refreshing="refreshing" :error="error" @retry="loadOrders">
      <div class="stats-grid">
        <div class="stat-card success">
          <div class="stat-label">{{ t('status.delivered') }}</div>
          <div class="stat-value">{{ statusCounts.delivered }}</div>
        </div>
        <div class="stat-card info">
          <div class="stat-label">{{ t('status.shipped') }}</div>
          <div class="stat-value">{{ statusCounts.shipped }}</div>
        </div>
        <div class="stat-card warning">
          <div class="stat-label">{{ t('status.processing') }}</div>
          <div class="stat-value">{{ statusCounts.processing }}</div>
        </div>
        <div class="stat-card danger">
          <div class="stat-label">{{ t('status.backordered') }}</div>
          <div class="stat-value">{{ statusCounts.backordered }}</div>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('orders.allOrders') }} ({{ orders.length }})</h3>
        </div>
        <div class="table-container">
          <table class="orders-table">
            <thead>
              <tr>
                <th class="col-order-number">{{ t('orders.table.orderNumber') }}</th>
                <th class="col-customer">{{ t('orders.table.customer') }}</th>
                <th class="col-items">{{ t('orders.table.items') }}</th>
                <th class="col-status">{{ t('orders.table.status') }}</th>
                <th class="col-date">{{ t('orders.table.orderDate') }}</th>
                <th class="col-date">{{ t('orders.table.expectedDelivery') }}</th>
                <th class="col-value">{{ t('orders.table.totalValue') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="row in orderRows" :key="row.order.id">
                <td class="col-order-number"><strong>{{ row.order.order_number }}</strong></td>
                <td class="col-customer">{{ row.customer }}</td>
                <td class="col-items">
                  <details class="items-details">
                    <summary class="items-summary">
                      {{ t('orders.itemsCount', { count: row.order.items.length }) }}
                    </summary>
                    <div class="items-dropdown">
                      <div v-for="item in row.items" :key="item.key" class="item-entry">
                        <span class="item-name">{{ item.name }}</span>
                        <span class="item-meta">{{ t('orders.quantity') }}: {{ item.quantity }} @ {{ currencySymbol }}{{ item.unitPrice }}</span>
                      </div>
                    </div>
                  </details>
                </td>
                <td class="col-status">
                  <span :class="['badge', row.statusClass]">
                    {{ row.statusLabel }}
                  </span>
                </td>
                <td class="col-date">{{ row.orderDate }}</td>
                <td class="col-date">{{ row.expectedDelivery }}</td>
                <td class="col-value"><strong>{{ currencySymbol }}{{ row.totalValue }}</strong></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </DataRegion>
  </div>
</template>

<script>
import DataRegion from '../components/DataRegion.vue'
import { ref, shallowRef, onMounted, watch, computed } from 'vue'
import { useDataLoader } from '../composables/useDataLoader'
import { api } from '../api'
import { useFilters } from '../composables/useFilters'
import { useI18n } from '../composables/useI18n'

export default {
  name: 'Orders',
  components: { DataRegion },
  setup() {
    const { t, currentCurrency, currentLocale, translateProductName, translateCustomerName } = useI18n()

    const currencySymbol = computed(() => {
      return currentCurrency.value === 'JPY' ? '¥' : '$'
    })
    const orders = shallowRef([])
    const submittedOrders = ref([])
    const submittedError = ref(null)

    // Use shared filters
    const {
      selectedPeriod,
      selectedLocation,
      selectedCategory,
      selectedStatus,
      getCurrentFilters
    } = useFilters()

    const { load: loadOrders, error, initialLoading, refreshing } = useDataLoader(
      () => api.getOrders(getCurrentFilters()),
      (fetchedOrders) => {
        // Sort orders by order_date (earliest first)
        orders.value = fetchedOrders.sort((a, b) => new Date(a.order_date) - new Date(b.order_date))
      }
    )

    // Independent of global filters
    const loadSubmittedOrders = async () => {
      try {
        submittedError.value = null
        submittedOrders.value = await api.getSubmittedOrders()
      } catch (err) {
        submittedError.value = 'Failed to load submitted orders: ' + err.message
      }
    }

    // Watch for filter changes and reload data
    watch([selectedPeriod, selectedLocation, selectedCategory, selectedStatus], () => {
      loadOrders()
    })

    const statusCounts = computed(() => {
      const counts = { delivered: 0, shipped: 0, processing: 0, backordered: 0 }
      for (const order of orders.value) {
        const key = order.status.toLowerCase()
        if (key in counts) counts[key]++
      }
      return counts
    })

    const getOrderStatusClass = (status) => {
      const statusMap = {
        'Delivered': 'success',
        'Shipped': 'info',
        'Processing': 'warning',
        'Backordered': 'danger'
      }
      return statusMap[status] || 'info'
    }

    const formatMoney = (value) => Number(value || 0).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })

    const formatDate = (dateString) => {
      const locale = currentLocale.value === 'ja' ? 'ja-JP' : 'en-US'
      const date = new Date(dateString)
      if (isNaN(date.getTime())) return dateString
      return date.toLocaleDateString(locale, {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
      })
    }

    const orderRows = computed(() => orders.value.map(order => ({
      order,
      customer: translateCustomerName(order.customer),
      items: order.items.map((item, idx) => ({
        key: `${item.sku}-${idx}`,
        name: translateProductName(item.name),
        quantity: item.quantity,
        unitPrice: item.unit_price
      })),
      statusClass: getOrderStatusClass(order.status),
      statusLabel: t(`status.${order.status.toLowerCase()}`),
      orderDate: formatDate(order.order_date),
      expectedDelivery: formatDate(order.expected_delivery),
      totalValue: order.total_value.toLocaleString()
    })))

    onMounted(() => {
      loadOrders()
      loadSubmittedOrders()
    })

    return {
      loadOrders,
      t,
      formatMoney,
      initialLoading,
      refreshing,
      error,
      orders,
      orderRows,
      statusCounts,
      submittedOrders,
      submittedError,
      formatDate,
      currencySymbol,
    }
  }
}
</script>

<style scoped>
.submitted-card {
  margin-bottom: 1.5rem;
}

.empty-state {
  padding: 2rem;
  text-align: center;
  color: #64748b;
}

/* Fixed table layout to prevent column shifting */
.orders-table {
  table-layout: fixed;
  width: 100%;
}

/* Column widths */
.col-order-number {
  width: 130px;
}

.col-customer {
  width: 180px;
}

.col-items {
  width: 200px;
}

.col-status {
  width: 130px;
}

.col-date {
  width: 140px;
}

.col-value {
  width: 120px;
}

/* Items details styling */
.items-details {
  position: relative;
}

.items-summary {
  cursor: pointer;
  color: #3b82f6;
  font-weight: 500;
  list-style: none;
  user-select: none;
  display: inline-block;
}

.items-summary::-webkit-details-marker {
  display: none;
}

.items-summary::before {
  content: '▶';
  display: inline-block;
  margin-right: 0.375rem;
  font-size: 0.75rem;
  transition: transform 0.2s;
}

.items-details[open] .items-summary::before {
  transform: rotate(90deg);
}

.items-summary:hover {
  color: #2563eb;
  text-decoration: underline;
}

/* Dropdown container */
.items-dropdown {
  position: absolute;
  top: 100%;
  left: 0;
  margin-top: 0.5rem;
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
  padding: 0.75rem;
  z-index: 10;
  min-width: 300px;
  max-width: 400px;
}

.item-entry {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  padding: 0.5rem;
  border-bottom: 1px solid #f1f5f9;
}

.item-entry:last-child {
  border-bottom: none;
}

.item-name {
  font-size: 0.875rem;
  font-weight: 500;
  color: #0f172a;
}

.item-meta {
  font-size: 0.813rem;
  color: #64748b;
}
</style>
