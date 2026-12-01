<template>
  <div class="backlog">
    <div class="page-header">
      <h2>{{ t("backlog.title") }}</h2>
      <p>{{ t("backlog.description") }}</p>
    </div>

    <div v-if="loading" class="loading">{{ t("backlog.loading") }}</div>
    <ErrorState v-else-if="error" @retry="loadBacklog" />
    <div v-else>
      <div class="stats-grid">
        <div class="stat-card danger">
          <div class="stat-label">{{ t("backlog.highPriority") }}</div>
          <div class="stat-value">
            {{ getBacklogByPriority("high").length }}
          </div>
        </div>
        <div class="stat-card warning">
          <div class="stat-label">{{ t("backlog.mediumPriority") }}</div>
          <div class="stat-value">
            {{ getBacklogByPriority("medium").length }}
          </div>
        </div>
        <div class="stat-card info">
          <div class="stat-label">{{ t("backlog.lowPriority") }}</div>
          <div class="stat-value">{{ getBacklogByPriority("low").length }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t("backlog.totalItems") }}</div>
          <div class="stat-value">{{ backlogItems.length }}</div>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t("backlog.itemsTitle") }}</h3>
        </div>
        <div v-if="backlogItems.length === 0" class="empty-state">
          <p class="empty-message">
            <svg
              class="check-icon"
              viewBox="0 0 20 20"
              width="20"
              height="20"
              aria-hidden="true"
              focusable="false"
            >
              <path
                d="M4 10.5l4 4 8-9"
                fill="none"
                stroke="currentColor"
                stroke-width="2.5"
                stroke-linecap="round"
                stroke-linejoin="round"
              />
            </svg>
            {{ t("backlog.empty") }}
          </p>
        </div>
        <div v-else class="table-container">
          <table>
            <thead>
              <tr>
                <th>{{ t("backlog.orderId") }}</th>
                <th>{{ t("backlog.sku") }}</th>
                <th>{{ t("backlog.itemName") }}</th>
                <th>{{ t("backlog.quantityNeeded") }}</th>
                <th>{{ t("backlog.quantityAvailable") }}</th>
                <th>{{ t("backlog.shortage") }}</th>
                <th>{{ t("backlog.daysDelayed") }}</th>
                <th>{{ t("backlog.priority") }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in backlogItems" :key="item.id">
                <td>
                  <strong>{{ item.order_id }}</strong>
                </td>
                <td>
                  <strong>{{ item.item_sku }}</strong>
                </td>
                <td>{{ translateProductName(item.item_name) }}</td>
                <td>{{ item.quantity_needed }}</td>
                <td>{{ item.quantity_available }}</td>
                <td>
                  <span class="badge danger">
                    {{
                      t("backlog.unitsShort", {
                        count: item.quantity_needed - item.quantity_available,
                      })
                    }}
                  </span>
                </td>
                <td>
                  <span
                    :style="{
                      color: item.days_delayed > 7 ? '#ef4444' : '#f59e0b',
                    }"
                  >
                    {{ t("backlog.days", { count: item.days_delayed }) }}
                  </span>
                </td>
                <td>
                  <span :class="['badge', item.priority]">
                    {{ t(`priority.${item.priority}`) }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, computed } from "vue";
import ErrorState from "../components/ErrorState.vue";
import { api } from "../api";
import { useFilters } from "../composables/useFilters";
import { useI18n } from "../composables/useI18n";

const { t, translateProductName } = useI18n();
const { selectedLocation, selectedCategory, getCurrentFilters } = useFilters();

const loading = ref(true);
const error = ref(false);
const allBacklogItems = ref([]);
const inventoryItems = ref([]);

// Filter backlog based on inventory filters
const backlogItems = computed(() => {
  if (selectedLocation.value === "all" && selectedCategory.value === "all") {
    return allBacklogItems.value;
  }
  const validSkus = new Set(inventoryItems.value.map((item) => item.sku));
  return allBacklogItems.value.filter((b) => validSkus.has(b.item_sku));
});

const loadBacklog = async () => {
  error.value = false;
  loading.value = true;
  try {
    const filters = getCurrentFilters();
    const [backlogData, inventoryData] = await Promise.all([
      api.getBacklog(),
      api.getInventory({
        warehouse: filters.warehouse,
        category: filters.category,
      }),
    ]);
    allBacklogItems.value = backlogData;
    inventoryItems.value = inventoryData;
  } catch (err) {
    console.error("Error loading backlog:", err);
    error.value = true;
  } finally {
    loading.value = false;
  }
};

const getBacklogByPriority = (priority) =>
  backlogItems.value.filter((item) => item.priority === priority);

watch([selectedLocation, selectedCategory], loadBacklog);
onMounted(loadBacklog);
</script>

<style scoped>
.empty-state {
  padding: 3rem;
  text-align: center;
}

.empty-message {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 1.125rem;
  color: #10b981;
  font-weight: 600;
}
</style>
