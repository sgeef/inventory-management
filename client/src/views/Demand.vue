<template>
  <div class="demand">
    <div class="page-header">
      <h2>{{ t('demand.title') }}</h2>
      <p>{{ t('demand.description') }}</p>
    </div>

    <DataRegion :initial-loading="initialLoading" :refreshing="refreshing" :error="error" @retry="loadForecasts">
      <div class="demand-trend-cards">
        <div class="trend-card increasing-card">
          <div class="trend-header">
            <div class="trend-icon">↑</div>
            <div>
              <div class="trend-label">{{ t('demand.increasingDemand') }}</div>
              <div class="trend-count">{{ t('demand.itemsCount', { count: trendGroups.increasing.items.length }) }}</div>
            </div>
          </div>
          <div class="trend-items">
            <div v-for="item in trendGroups.increasing.top" :key="item.id" class="trend-item">
              <span class="item-name">{{ item.item_name }}</span>
              <span class="item-change">{{ item.changePercent }}%</span>
            </div>
            <div v-if="trendGroups.increasing.items.length > 5" class="more-items">
              +{{ trendGroups.increasing.items.length - 5 }} {{ t('demand.more') }}
            </div>
          </div>
        </div>

        <div class="trend-card stable-card">
          <div class="trend-header">
            <div class="trend-icon">→</div>
            <div>
              <div class="trend-label">{{ t('demand.stableDemand') }}</div>
              <div class="trend-count">{{ t('demand.itemsCount', { count: trendGroups.stable.items.length }) }}</div>
            </div>
          </div>
          <div class="trend-items">
            <div v-for="item in trendGroups.stable.top" :key="item.id" class="trend-item">
              <span class="item-name">{{ item.item_name }}</span>
              <span class="item-change neutral">{{ item.changePercent }}%</span>
            </div>
            <div v-if="trendGroups.stable.items.length > 5" class="more-items">
              +{{ trendGroups.stable.items.length - 5 }} {{ t('demand.more') }}
            </div>
          </div>
        </div>

        <div class="trend-card decreasing-card">
          <div class="trend-header">
            <div class="trend-icon">↓</div>
            <div>
              <div class="trend-label">{{ t('demand.decreasingDemand') }}</div>
              <div class="trend-count">{{ t('demand.itemsCount', { count: trendGroups.decreasing.items.length }) }}</div>
            </div>
          </div>
          <div class="trend-items">
            <div v-for="item in trendGroups.decreasing.top" :key="item.id" class="trend-item">
              <span class="item-name">{{ item.item_name }}</span>
              <span class="item-change">{{ item.changePercent }}%</span>
            </div>
            <div v-if="trendGroups.decreasing.items.length > 5" class="more-items">
              +{{ trendGroups.decreasing.items.length - 5 }} {{ t('demand.more') }}
            </div>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('demand.demandForecasts') }}</h3>
        </div>
        <div class="table-container">
          <table>
            <thead>
              <tr>
                <th>{{ t('demand.table.sku') }}</th>
                <th>{{ t('demand.table.itemName') }}</th>
                <th>{{ t('demand.table.currentDemand') }}</th>
                <th>{{ t('demand.table.forecastedDemand') }}</th>
                <th>{{ t('demand.table.change') }}</th>
                <th>{{ t('demand.table.trend') }}</th>
                <th>{{ t('demand.table.period') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="forecast in forecastRows" :key="forecast.id">
                <td><strong>{{ forecast.item_sku }}</strong></td>
                <td>{{ forecast.item_name }}</td>
                <td>{{ forecast.current_demand }}</td>
                <td><strong>{{ forecast.forecasted_demand }}</strong></td>
                <td>
                  <span :style="{ color: forecast.changeColor }">
                    {{ forecast.changePercent }}%
                  </span>
                </td>
                <td>
                  <span :class="['badge', forecast.trend]">
                    {{ t(`trends.${forecast.trend}`) }}
                  </span>
                </td>
                <td>{{ forecast.periodLabel }}</td>
              </tr>
            </tbody>
          </table>
          <div v-if="forecastRows.length === 0" class="empty-state">
            <p>{{ t('emptyState.demandFilters') }}</p>
          </div>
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
  name: 'Demand',
  components: { DataRegion },
  setup() {
    const { t, currentLocale } = useI18n()
    const allForecasts = shallowRef([])
    const inventoryItems = shallowRef([])

    // Use shared filters
    const { selectedLocation, selectedCategory, getCurrentFilters } = useFilters()

    // Filter forecasts based on inventory filters
    const forecasts = computed(() => {
      if (selectedLocation.value === 'all' && selectedCategory.value === 'all') {
        return allForecasts.value
      }

      // Get SKUs of items that match the filters
      const validSkus = new Set(inventoryItems.value.map(item => item.sku))
      return allForecasts.value.filter(f => validSkus.has(f.item_sku))
    })

    // Forecasts take no filters, so fetch them only once; inventory follows the filters
    let forecastsPromise = null
    const { load: loadForecasts, error, initialLoading, refreshing } = useDataLoader(
      () => {
        const filters = getCurrentFilters()
        if (!forecastsPromise) {
          forecastsPromise = api.getDemandForecasts().catch((err) => {
            forecastsPromise = null
            throw err
          })
        }
        return Promise.all([
          forecastsPromise,
          api.getInventory({ warehouse: filters.warehouse, category: filters.category })
        ])
      },
      ([forecastsData, inventoryData]) => {
        allForecasts.value = forecastsData
        inventoryItems.value = inventoryData
      }
    )

    // Watch for filter changes and reload data
    watch([selectedLocation, selectedCategory], () => {
      loadForecasts()
    })

    const getChangePercent = (forecast) => {
      const change = ((forecast.forecasted_demand - forecast.current_demand) / forecast.current_demand * 100).toFixed(1)
      return change > 0 ? `+${change}` : change
    }

    const getChangeColor = (forecast) => {
      const change = forecast.forecasted_demand - forecast.current_demand
      const changePercent = Math.abs((change / forecast.current_demand) * 100)

      // If change is within ±2%, consider it stable and show blue
      if (changePercent <= 2) {
        return '#3b82f6' // Blue for stable
      }

      if (change > 0) return '#10b981' // Green for increasing
      if (change < 0) return '#ef4444' // Red for decreasing
      return '#3b82f6' // Blue for no change
    }

    const translatePeriod = (period) => {
      // Period values like "Next 3 months", "Q1 2025", "30 days", etc.
      if (currentLocale.value === 'ja') {
        return period
          .replace(/Next\s+/i, '次の')
          .replace(/\s+months/i, 'か月')
          .replace(/\s+month/i, 'か月')
          .replace(/\s+days/i, '日間')
          .replace(/\s+day/i, '日')
          .replace('Q1', '第1四半期')
          .replace('Q2', '第2四半期')
          .replace('Q3', '第3四半期')
          .replace('Q4', '第4四半期')
      }
      return period
    }

    const forecastRows = computed(() => forecasts.value.map(f => ({
      ...f,
      changePercent: getChangePercent(f),
      changeColor: getChangeColor(f),
      periodLabel: translatePeriod(f.period)
    })))

    const trendGroups = computed(() => {
      const groups = {
        increasing: { items: [], top: [] },
        stable: { items: [], top: [] },
        decreasing: { items: [], top: [] }
      }
      for (const row of forecastRows.value) {
        if (groups[row.trend]) groups[row.trend].items.push(row)
      }
      for (const group of Object.values(groups)) group.top = group.items.slice(0, 5)
      return groups
    })

    onMounted(loadForecasts)

    return {
      loadForecasts,
      t,
      initialLoading,
      refreshing,
      error,
      forecastRows,
      trendGroups
    }
  }
}
</script>

<style scoped>
.demand-trend-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.trend-card {
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  padding: 1.5rem;
  transition: all 0.2s ease;
}

.trend-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

.increasing-card {
  border-left: 4px solid #10b981;
}

.stable-card {
  border-left: 4px solid #3b82f6;
}

.decreasing-card {
  border-left: 4px solid #ef4444;
}

.trend-header {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-bottom: 1rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid #f1f5f9;
}

.trend-icon {
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 10px;
  font-size: 1.75rem;
  font-weight: 700;
  flex-shrink: 0;
}

.increasing-card .trend-icon {
  background: #d1fae5;
  color: #059669;
}

.stable-card .trend-icon {
  background: #dbeafe;
  color: #2563eb;
}

.decreasing-card .trend-icon {
  background: #fee2e2;
  color: #dc2626;
}

.trend-label {
  font-size: 0.875rem;
  font-weight: 600;
  color: #64748b;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.trend-count {
  font-size: 1.5rem;
  font-weight: 700;
  color: #0f172a;
  margin-top: 0.25rem;
}

.trend-items {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.trend-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.5rem 0.75rem;
  background: #f8fafc;
  border-radius: 6px;
  transition: background 0.2s;
}

.trend-item:hover {
  background: #f1f5f9;
}

.item-name {
  font-size: 0.875rem;
  color: #0f172a;
  font-weight: 500;
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  margin-right: 1rem;
}

.item-change {
  font-size: 0.813rem;
  font-weight: 700;
  flex-shrink: 0;
}

.increasing-card .item-change {
  color: #059669;
}

.stable-card .item-change {
  color: #3b82f6;
}

.decreasing-card .item-change {
  color: #dc2626;
}

.item-change.neutral {
  color: #64748b;
}

.more-items {
  font-size: 0.813rem;
  color: #64748b;
  font-style: italic;
  text-align: center;
  padding: 0.5rem;
}

.empty-state {
  padding: 2.5rem 1.5rem;
  text-align: center;
  color: #64748b;
  font-size: 0.875rem;
}
</style>
