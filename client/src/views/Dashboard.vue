<template>
  <div class="dashboard">
    <div class="page-header">
      <h2>{{ t("dashboard.title") }}</h2>
    </div>

    <DataRegion :initial-loading="initialLoading" :refreshing="refreshing" :error="error" @retry="loadData">
      <!-- Key Performance Indicators -->
      <div class="kpi-section">
        <h3 class="section-title">{{ t("dashboard.kpi.title") }}</h3>
        <div class="kpi-grid">
          <div class="kpi-card">
            <div class="kpi-header">
              <span class="kpi-label">{{
                t("dashboard.kpi.inventoryTurnover")
              }}</span>
            </div>
            <div class="kpi-value">4.2</div>
            <div class="kpi-goal">
              {{ t("dashboard.kpi.goal") }}: 4.5 (-6.67%)
            </div>
            <div class="kpi-progress-bar">
              <div class="kpi-progress" style="width: 93.33%"></div>
            </div>
          </div>

          <div class="kpi-card">
            <div class="kpi-header">
              <span class="kpi-label">{{
                t("dashboard.kpi.ordersFulfilled")
              }}</span>
            </div>
            <div class="kpi-value">{{ ordersData.fulfilled }}</div>
            <div class="kpi-goal">
              {{ t("dashboard.kpi.goal") }}: {{ ordersData.goal }} ({{
                ordersPercent
              }}%)
            </div>
            <div class="kpi-progress-bar">
              <div
                class="kpi-progress"
                :style="{
                  width:
                    ordersPercent + '%',
                }"
              ></div>
            </div>
          </div>

          <div class="kpi-card">
            <div class="kpi-header">
              <span class="kpi-label">{{
                t("dashboard.kpi.orderFillRate")
              }}</span>
            </div>
            <div class="kpi-value">{{ fillRate }}%</div>
            <div class="kpi-goal">
              {{ t("dashboard.kpi.goal") }}: 95% ({{
                fillRate - 95 > 0 ? "+" : ""
              }}{{ (fillRate - 95).toFixed(2) }}%)
            </div>
            <div class="kpi-progress-bar">
              <div
                class="kpi-progress success"
                :style="{ width: (fillRate / 95) * 100 + '%' }"
              ></div>
            </div>
          </div>

          <div class="kpi-card">
            <div class="kpi-header">
              <span class="kpi-label">{{
                t(
                  selectedPeriod === "all"
                    ? "dashboard.kpi.revenueYTD"
                    : "dashboard.kpi.revenueMTD",
                )
              }}</span>
            </div>
            <div class="kpi-value">
              {{
                formatCurrency(
                  Math.round(summary.total_orders_value),
                  selectedCurrency,
                )
              }}
            </div>
            <div class="kpi-goal">
              {{ t("dashboard.kpi.goal") }}:
              {{ formatCurrency(revenueGoal, selectedCurrency) }} ({{
                summary.total_orders_value > revenueGoal ? "+" : ""
              }}{{
                ((summary.total_orders_value / revenueGoal - 1) * 100).toFixed(
                  1,
                )
              }}%)
            </div>
            <div class="kpi-progress-bar">
              <div
                class="kpi-progress"
                :style="{
                  width:
                    Math.min(
                      (summary.total_orders_value / revenueGoal) * 100,
                      100,
                    ) + '%',
                }"
              ></div>
            </div>
          </div>

          <div class="kpi-card">
            <div class="kpi-header">
              <span class="kpi-label">{{
                t("dashboard.kpi.avgProcessingTime")
              }}</span>
            </div>
            <div class="kpi-value">2.8</div>
            <div class="kpi-goal">
              {{ t("dashboard.kpi.goal") }}: 3.0 (-6.67%)
            </div>
            <div class="kpi-progress-bar">
              <div class="kpi-progress success" style="width: 93.33%"></div>
            </div>
          </div>
        </div>
      </div>

      <!-- Summary Section -->
      <div class="summary-section">
        <h3 class="section-title">{{ t("dashboard.summary.title") }}</h3>
      </div>

      <!-- Charts Grid -->
      <div class="charts-grid">
        <!-- Order Health Dashboard -->
        <div class="card chart-card">
          <div class="card-header">
            <h3 class="card-title">{{ t("dashboard.orderHealth.title") }}</h3>
          </div>
          <div class="chart-content">
            <div class="order-health-container">
              <!-- Left: Donut Chart -->
              <div class="order-health-chart">
                <svg
                  viewBox="0 0 200 200"
                  class="donut-svg-compact"
                  role="img"
                  aria-labelledby="chart-order-status-summary"
                >
                  <circle
                    cx="100"
                    cy="100"
                    r="65"
                    fill="none"
                    stroke="#e2e8f0"
                    stroke-width="25"
                  />
                  <circle
                    cx="100"
                    cy="100"
                    r="65"
                    fill="none"
                    stroke="#10b981"
                    stroke-width="25"
                    :stroke-dasharray="`${donut.delivered} 408`"
                    stroke-dashoffset="0"
                    transform="rotate(-90 100 100)"
                  />
                  <circle
                    cx="100"
                    cy="100"
                    r="65"
                    fill="none"
                    stroke="#3b82f6"
                    stroke-width="25"
                    :stroke-dasharray="`${donut.shipped} 408`"
                    :stroke-dashoffset="`-${donut.delivered}`"
                    transform="rotate(-90 100 100)"
                  />
                  <circle
                    cx="100"
                    cy="100"
                    r="65"
                    fill="none"
                    stroke="#f59e0b"
                    stroke-width="25"
                    :stroke-dasharray="`${donut.processing} 408`"
                    :stroke-dashoffset="`-${donut.delivered + donut.shipped}`"
                    transform="rotate(-90 100 100)"
                  />
                  <circle
                    cx="100"
                    cy="100"
                    r="65"
                    fill="none"
                    stroke="#ef4444"
                    stroke-width="25"
                    :stroke-dasharray="`${donut.backordered} 408`"
                    :stroke-dashoffset="`-${donut.delivered + donut.shipped + donut.processing}`"
                    transform="rotate(-90 100 100)"
                  />
                  <text
                    x="100"
                    y="90"
                    text-anchor="middle"
                    class="donut-center-label"
                  >
                    {{ t("dashboard.orderHealth.total") }}
                  </text>
                  <text
                    x="100"
                    y="120"
                    text-anchor="middle"
                    class="donut-center-value"
                  >
                    {{ orderHealthMetrics.totalOrders }}
                  </text>
                </svg>
                <ChartDataTable
                  id="chart-order-status-summary"
                  :caption="t('dashboard.orderHealth.title')"
                  :headers="[t('chartA11y.status'), t('chartA11y.orders')]"
                  :rows="[
                    [t('status.delivered'), statusData.delivered],
                    [t('status.shipped'), statusData.shipped],
                    [t('status.processing'), statusData.processing],
                    [t('status.backordered'), statusData.backordered],
                  ]"
                />
                <div class="donut-legend-compact">
                  <div class="legend-item-compact">
                    <span class="legend-dot" style="background: #10b981"></span
                    >{{ t("status.delivered") }}: {{ statusData.delivered }}
                  </div>
                  <div class="legend-item-compact">
                    <span class="legend-dot" style="background: #3b82f6"></span
                    >{{ t("status.shipped") }}: {{ statusData.shipped }}
                  </div>
                  <div class="legend-item-compact">
                    <span class="legend-dot" style="background: #f59e0b"></span
                    >{{ t("status.processing") }}: {{ statusData.processing }}
                  </div>
                  <div class="legend-item-compact">
                    <span class="legend-dot" style="background: #ef4444"></span
                    >{{ t("status.backordered") }}: {{ statusData.backordered }}
                  </div>
                </div>
              </div>

              <!-- Right: Health Metrics -->
              <div class="order-health-metrics">
                <div class="health-metric">
                  <div class="health-metric-label">
                    {{ t("dashboard.orderHealth.revenue") }}
                  </div>
                  <div class="health-metric-value">
                    {{
                      formatCurrency(
                        orderHealthMetrics.totalValue,
                        selectedCurrency,
                      )
                    }}
                  </div>
                </div>
                <div class="health-metric">
                  <div class="health-metric-label">
                    {{ t("dashboard.orderHealth.avgOrderValue") }}
                  </div>
                  <div class="health-metric-value">
                    {{
                      formatCurrency(
                        orderHealthMetrics.avgOrderValue,
                        selectedCurrency,
                      )
                    }}
                  </div>
                </div>
                <div class="health-metric">
                  <div class="health-metric-label">
                    {{ t("dashboard.orderHealth.onTimeRate") }}
                  </div>
                  <div
                    class="health-metric-value"
                    :class="{
                      'metric-good': orderHealthMetrics.onTimeRate >= 90,
                      'metric-warning':
                        orderHealthMetrics.onTimeRate < 90 &&
                        orderHealthMetrics.onTimeRate >= 75,
                      'metric-bad': orderHealthMetrics.onTimeRate < 75,
                    }"
                  >
                    {{ orderHealthMetrics.onTimeRate.toFixed(1) }}%
                  </div>
                </div>
                <div class="health-metric">
                  <div class="health-metric-label">
                    {{ t("dashboard.orderHealth.avgFulfillmentDays") }}
                  </div>
                  <div class="health-metric-value">
                    {{ orderHealthMetrics.avgFulfillmentDays.toFixed(1) }}
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Inventory by Category -->
        <div class="card chart-card">
          <div class="card-header">
            <h3 class="card-title">
              {{ t("dashboard.inventoryValue.title") }}
            </h3>
          </div>
          <div class="chart-content">
            <div class="horizontal-bar-chart" v-if="categoryRows.length > 0">
              <div
                v-for="cat in categoryRows"
                :key="cat.name"
                class="h-bar-item"
              >
                <div class="h-bar-label">{{ cat.label }}</div>
                <div class="h-bar-container">
                  <div
                    class="h-bar"
                    :style="{ width: cat.widthPct + '%', background: cat.color }"
                  >
                    <span class="h-bar-value">{{ cat.valueLabel }}</span>
                  </div>
                </div>
              </div>
            </div>
            <div v-else class="no-data">
              {{ t("dashboard.inventoryShortages.noData") }}
            </div>
          </div>
        </div>

        <!-- Inventory Shortages -->
        <div class="card chart-card full-width">
          <div class="card-header">
            <h3 class="card-title">
              {{ t("dashboard.inventoryShortages.title") }} ({{
                backlogItems.length
              }})
            </h3>
          </div>
          <div v-if="backlogItems.length === 0" class="no-backlog">
            <svg
              xmlns="http://www.w3.org/2000/svg"
              viewBox="0 0 20 20"
              fill="currentColor"
              class="success-icon"
            >
              <path
                fill-rule="evenodd"
                d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                clip-rule="evenodd"
              />
            </svg>
            <p class="no-backlog-text">
              {{ t("dashboard.inventoryShortages.noShortages") }}
            </p>
          </div>
          <div v-else class="table-container">
            <table>
              <thead>
                <tr>
                  <th>{{ t("dashboard.inventoryShortages.orderId") }}</th>
                  <th>{{ t("dashboard.inventoryShortages.sku") }}</th>
                  <th>{{ t("dashboard.inventoryShortages.itemName") }}</th>
                  <th>
                    {{ t("dashboard.inventoryShortages.quantityNeeded") }}
                  </th>
                  <th>
                    {{ t("dashboard.inventoryShortages.quantityAvailable") }}
                  </th>
                  <th>{{ t("dashboard.inventoryShortages.shortage") }}</th>
                  <th>{{ t("dashboard.inventoryShortages.daysDelayed") }}</th>
                  <th>{{ t("dashboard.inventoryShortages.priority") }}</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="row in backlogRows" :key="row.item.id">
                  <td @click="showBacklogDetail(row.item)" style="cursor: pointer">
                    <button
                      type="button"
                      class="row-action"
                      :aria-label="t('dashboard.inventoryShortages.viewDetails', { order: row.item.order_id })"
                      @click.stop="showBacklogDetail(row.item)"
                    >
                      <strong>{{ row.item.order_id }}</strong>
                    </button>
                  </td>
                  <td @click="showBacklogDetail(row.item)" style="cursor: pointer">
                    <strong>{{ row.item.item_sku }}</strong>
                  </td>
                  <td @click="showBacklogDetail(row.item)" style="cursor: pointer">
                    {{ row.name }}
                  </td>
                  <td @click="showBacklogDetail(row.item)" style="cursor: pointer">
                    {{ row.item.quantity_needed }}
                  </td>
                  <td @click="showBacklogDetail(row.item)" style="cursor: pointer">
                    {{ row.item.quantity_available }}
                  </td>
                  <td @click="showBacklogDetail(row.item)" style="cursor: pointer">
                    <span class="badge danger">
                      {{
                        row.shortage
                      }}
                      {{ t("dashboard.inventoryShortages.unitsShort") }}
                    </span>
                  </td>
                  <td @click="showBacklogDetail(row.item)" style="cursor: pointer">
                    <span
                      :style="{
                        color: row.item.days_delayed > 7 ? '#ef4444' : '#f59e0b',
                        fontWeight: 600,
                      }"
                    >
                      {{ row.item.days_delayed }}
                      {{ t("dashboard.inventoryShortages.days") }}
                    </span>
                  </td>
                  <td @click="showBacklogDetail(row.item)" style="cursor: pointer">
                    <span :class="['badge', row.item.priority]">
                      {{ row.priorityLabel }}
                    </span>
                  </td>
                  <td>
                    <button
                      v-if="!row.item.purchase_order_id"
                      @click.stop="openPOModal(row.item)"
                      class="po-button create"
                    >
                      {{ t("purchaseOrder.createButton") }}
                    </button>
                    <button
                      v-else
                      @click.stop="viewPO(row.item)"
                      class="po-button view"
                    >
                      {{ t("purchaseOrder.viewButton") }}
                    </button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <!-- Top Products Table -->
        <div class="card chart-card full-width">
          <div class="card-header">
            <h3 class="card-title">{{ t("dashboard.topProducts.title") }}</h3>
          </div>
          <div class="table-container">
            <table>
              <thead>
                <tr>
                  <th>{{ t("dashboard.topProducts.product") }}</th>
                  <th>{{ t("dashboard.topProducts.sku") }}</th>
                  <th>{{ t("dashboard.topProducts.category") }}</th>
                  <th>{{ t("dashboard.topProducts.unitsOrdered") }}</th>
                  <th>{{ t("dashboard.topProducts.revenue") }}</th>
                  <th>{{ t("dashboard.topProducts.firstOrder") }}</th>
                  <th>{{ t("dashboard.topProducts.stockStatus") }}</th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="item in topProductRows"
                  :key="item.sku"
                  class="clickable-row"
                  @click="showProductDetail(item)"
                >
                  <td>
                    <button
                      type="button"
                      class="row-action"
                      :aria-label="t('dashboard.topProducts.viewDetails', { name: item.displayName })"
                      @click.stop="showProductDetail(item)"
                    >
                      <strong>{{ item.displayName }}</strong>
                    </button>
                  </td>
                  <td>{{ item.sku }}</td>
                  <td>{{ item.categoryLabel }}</td>
                  <td>{{ item.unitsOrdered }}</td>
                  <td>
                    <strong>{{
                      item.revenueLabel
                    }}</strong>
                  </td>
                  <td>{{ item.firstOrderLabel }}</td>
                  <td>
                    <span :class="['badge', item.stockBadge]">
                      {{ item.stockLabel }}
                    </span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </DataRegion>

    <ProductDetailModal
      :is-open="showProductModal"
      :product="selectedProduct"
      @close="showProductModal = false"
    />

    <BacklogDetailModal
      :is-open="showBacklogModal"
      :backlog-item="selectedBacklogItem"
      @close="showBacklogModal = false"
    />

    <PurchaseOrderModal
      :is-open="showPOModal"
      :backlog-item="selectedBacklogForPO"
      :mode="poModalMode"
      @close="showPOModal = false"
      @po-created="handlePOCreated"
    />
  </div>
</template>

<script>
import DataRegion from "../components/DataRegion.vue";
import { ref, shallowRef, onMounted, computed, watch } from "vue";
import { api } from "../api";
import { useFilters } from "../composables/useFilters";
import { useI18n } from "../composables/useI18n";
import { useDataLoader } from "../composables/useDataLoader";
import { useToast } from "../composables/useToast";
import { formatCurrency } from "../utils/currency";
import ProductDetailModal from "../components/ProductDetailModal.vue";
import BacklogDetailModal from "../components/BacklogDetailModal.vue";
import PurchaseOrderModal from "../components/PurchaseOrderModal.vue";

const EMPTY_STATUS_COUNTS = {
  delivered: 0,
  shipped: 0,
  processing: 0,
  backordered: 0,
};

export default {
  name: "Dashboard",
  components: {
    DataRegion,
    ProductDetailModal,
    BacklogDetailModal,
    PurchaseOrderModal,
  },
  setup() {
    const {
      t,
      currentCurrency,
      currentLocale,
      translateProductName,
      translateWarehouse,
    } = useI18n();
    const toast = useToast();
    const summary = ref({});
    // Large lists are replaced wholesale, never mutated in place
    const inventoryItems = shallowRef([]);
    const allBacklogItems = ref([]);

    // Modal state
    const showProductModal = ref(false);
    const selectedProduct = ref(null);
    const showBacklogModal = ref(false);
    const selectedBacklogItem = ref(null);
    const showPOModal = ref(false);
    const selectedBacklogForPO = ref(null);
    const poModalMode = ref("create");

    // Use shared filters
    const {
      selectedPeriod,
      selectedLocation,
      selectedCategory,
      selectedStatus,
      getCurrentFilters,
    } = useFilters();

    const ordersData = ref({ fulfilled: 187, goal: 200 });
    const fillRate = ref(96.8);

    const ordersPercent = computed(() =>
      ((ordersData.value.fulfilled / ordersData.value.goal) * 100).toFixed(2),
    );

    const revenueGoal = computed(() => {
      // $800K per month, so if looking at all months (12 months), goal is 12 * 800K = 9.6M
      const monthlyGoal = 800000;
      if (selectedPeriod.value === "all") {
        return monthlyGoal * 12; // $9,600,000 for the full year
      }
      return monthlyGoal; // $800,000 for a single month
    });

    // Order aggregates come from /api/dashboard/summary (computed server-side)
    const statusData = computed(
      () => summary.value.status_counts || EMPTY_STATUS_COUNTS,
    );

    // Circumference of the r=65 donut circles in the template
    const DONUT_CIRCUMFERENCE = 2 * Math.PI * 65;

    const donut = computed(() => {
      const counts = statusData.value;
      const total =
        counts.delivered +
        counts.shipped +
        counts.processing +
        counts.backordered;
      const segment = (value) =>
        total > 0 ? (value / total) * DONUT_CIRCUMFERENCE : 0;
      return {
        delivered: segment(counts.delivered),
        shipped: segment(counts.shipped),
        processing: segment(counts.processing),
        backordered: segment(counts.backordered),
      };
    });

    const orderHealthMetrics = computed(() => ({
      totalOrders: summary.value.order_count || 0,
      totalValue: summary.value.total_orders_value || 0,
      avgOrderValue: summary.value.avg_order_value || 0,
      onTimeRate: summary.value.on_time_rate || 0,
      avgFulfillmentDays: summary.value.avg_fulfillment_days || 0,
    }));

    const translateCategory = (category) => {
      const categoryMap = {
        "Circuit Boards": t("categories.circuitBoards"),
        Sensors: t("categories.sensors"),
        Actuators: t("categories.actuators"),
        Controllers: t("categories.controllers"),
        "Power Supplies": t("categories.powerSupplies"),
      };
      return categoryMap[category] || category;
    };

    const categoryRows = computed(() => {
      const categories = summary.value.inventory_by_category || [];
      const max = Math.max(1, ...categories.map((c) => c.value));
      // Single neutral slate color for all categories
      return categories.map((cat) => ({
        name: cat.name,
        label: translateCategory(cat.name),
        widthPct: (cat.value / max) * 100,
        color: "#64748b",
        valueLabel:
          currentCurrency.value === "JPY"
            ? formatCurrency(cat.value, currentCurrency.value)
            : `$${(cat.value / 1000).toFixed(1)}K`,
      }));
    });

    const formatDate = (dateString) => {
      if (!dateString) return "-";
      const locale = currentLocale.value === "ja" ? "ja-JP" : "en-US";
      const date = new Date(dateString);
      if (isNaN(date.getTime())) return "-";
      return date.toLocaleDateString(locale, {
        month: "short",
        day: "numeric",
        year: "numeric",
      });
    };

    const getStockBadge = (level) => {
      if (level === "In Stock") return "success";
      if (level === "Low Stock") return "warning";
      return "danger";
    };

    const translateStockLevel = (stockLevel) => {
      const stockMap = {
        "In Stock": t("status.inStock"),
        "Low Stock": t("status.lowStock"),
      };
      return stockMap[stockLevel] || stockLevel;
    };

    const translatePriority = (priority) => {
      const priorityMap = {
        high: t("priority.high"),
        medium: t("priority.medium"),
        low: t("priority.low"),
        High: t("priority.high"),
        Medium: t("priority.medium"),
        Low: t("priority.low"),
      };
      return priorityMap[priority] || priority;
    };

    // Top products are aggregated by the server; map to the shape the
    // product details modal expects (including current stock and reorder point)
    const topProducts = computed(() =>
      (summary.value.top_products || []).map((p) => ({
        name: p.name,
        sku: p.sku,
        category: p.category,
        warehouse: p.warehouse,
        unitsOrdered: p.units_ordered,
        revenue: p.revenue,
        stockLevel: p.stock_level,
        quantityOnHand: p.quantity_on_hand,
        reorderPoint: p.reorder_point,
        firstOrderDate: p.first_order_date,
      })),
    );

    const topProductRows = computed(() =>
      topProducts.value.map((p) => ({
        ...p,
        displayName: translateProductName(p.name),
        categoryLabel: translateCategory(p.category),
        revenueLabel: formatCurrency(p.revenue, currentCurrency.value),
        firstOrderLabel: formatDate(p.firstOrderDate),
        stockBadge: getStockBadge(p.stockLevel),
        stockLabel: translateStockLevel(p.stockLevel),
      })),
    );

    // Filter backlog based on inventory filters
    const backlogItems = computed(() => {
      if (
        selectedLocation.value === "all" &&
        selectedCategory.value === "all"
      ) {
        return allBacklogItems.value;
      }

      // Get SKUs of items that match the filters
      const validSkus = new Set(inventoryItems.value.map((item) => item.sku));
      return allBacklogItems.value.filter((b) => validSkus.has(b.item_sku));
    });

    const backlogRows = computed(() =>
      backlogItems.value.map((item) => ({
        item,
        name: translateProductName(item.item_name),
        priorityLabel: translatePriority(item.priority),
        shortage: Math.abs(item.quantity_needed - item.quantity_available),
      })),
    );

    // Backlog takes no filters: fetch it once and reuse it
    let backlogPromise = null;
    const fetchBacklogOnce = () => {
      if (!backlogPromise) {
        backlogPromise = api.getBacklog().catch((err) => {
          backlogPromise = null;
          throw err;
        });
      }
      return backlogPromise;
    };

    const {
      load: loadData,
      error,
      initialLoading,
      refreshing,
    } = useDataLoader(
      () => {
        const filters = getCurrentFilters();
        return Promise.all([
          api.getDashboardSummary(filters),
          api.getInventory(filters),
          fetchBacklogOnce(),
        ]);
      },
      ([summaryData, inventoryData, backlogData]) => {
        summary.value = summaryData;
        inventoryItems.value = inventoryData;
        // Keep local purchase order updates when the backlog was already loaded
        if (allBacklogItems.value !== backlogData) {
          allBacklogItems.value = backlogData;
        }
      },
    );

    const showProductDetail = (product) => {
      selectedProduct.value = product;
      showProductModal.value = true;
    };

    const showBacklogDetail = (item) => {
      selectedBacklogItem.value = item;
      showBacklogModal.value = true;
    };

    const openPOModal = (item) => {
      selectedBacklogForPO.value = item;
      poModalMode.value = "create";
      showPOModal.value = true;
    };

    const viewPO = (item) => {
      selectedBacklogForPO.value = item;
      poModalMode.value = "view";
      showPOModal.value = true;
    };

    const handlePOCreated = (poData) => {
      // Update the backlog item with the new PO ID
      const item = allBacklogItems.value.find(
        (b) => b.id === poData.backlog_item_id,
      );
      if (item) {
        item.purchase_order_id = poData.id;
        item.purchase_order = poData;
      }
      showPOModal.value = false;
      toast.success(
        t("toast.poCreated", {
          id: poData.id,
          order: item ? item.order_id : poData.backlog_item_id,
        }),
      );
    };

    // Watch for filter changes and reload data
    watch(
      [selectedPeriod, selectedLocation, selectedCategory, selectedStatus],
      () => {
        loadData();
      },
    );

    onMounted(loadData);

    return {
      loadData,
      t,
      initialLoading,
      refreshing,
      error,
      summary,
      ordersData,
      ordersPercent,
      fillRate,
      donut,
      statusData,
      orderHealthMetrics,
      categoryRows,
      topProductRows,
      backlogItems,
      backlogRows,
      revenueGoal,
      showProductModal,
      selectedProduct,
      showProductDetail,
      showBacklogModal,
      selectedBacklogItem,
      showBacklogDetail,
      selectedPeriod,
      selectedCurrency: currentCurrency,
      formatCurrency,
      Math,
      showPOModal,
      selectedBacklogForPO,
      poModalMode,
      openPOModal,
      viewPO,
      handlePOCreated,
    };
  },
};
</script>


<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.header-meta {
  font-size: 0.813rem;
  color: #64748b;
}

.kpi-section {
  margin-bottom: 1.5rem;
}

.section-title {
  font-size: 1rem;
  font-weight: 600;
  color: #475569;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin-bottom: 1rem;
}

.kpi-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 1rem;
}

.kpi-card {
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  padding: 1rem;
}

.kpi-header {
  margin-bottom: 0.75rem;
}

.kpi-label {
  font-size: 0.813rem;
  font-weight: 600;
  color: #64748b;
  text-transform: uppercase;
  letter-spacing: 0.025em;
}

.kpi-value {
  font-size: 2rem;
  font-weight: 700;
  color: #0f172a;
  margin-bottom: 0.5rem;
  letter-spacing: -0.025em;
}

.kpi-goal {
  font-size: 0.813rem;
  color: #64748b;
  margin-bottom: 0.75rem;
}

.kpi-progress-bar {
  width: 100%;
  height: 6px;
  background: #f1f5f9;
  border-radius: 3px;
  overflow: hidden;
}

.kpi-progress {
  height: 100%;
  background: #3b82f6;
  border-radius: 3px;
  transition: width 0.6s ease;
}

.kpi-progress.success {
  background: #10b981;
}

.charts-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1.25rem;
  margin-bottom: 1.5rem;
}

.chart-card.full-width {
  grid-column: 1 / -1;
}

.chart-content {
  padding: 1rem;
}

.donut-chart {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 3rem;
}

.donut-svg {
  width: 200px;
  height: 200px;
}

.donut-legend {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 0.625rem;
  font-size: 0.875rem;
  color: #475569;
}

.legend-dot {
  width: 10px;
  height: 10px;
  border-radius: 2px;
}

/* Order Health Dashboard Styles */
.order-health-container {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1.5rem;
  align-items: center;
  padding: 1rem;
  min-height: 240px;
}

.order-health-chart {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 1rem;
  padding: 0 1rem;
}

.donut-svg-compact {
  width: 200px;
  height: 200px;
}

.donut-center-label {
  font-size: 12px;
  fill: #64748b;
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.donut-center-value {
  font-size: 36px;
  fill: #0f172a;
  font-weight: 700;
}

.donut-legend-compact {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 0.625rem 1.25rem;
}

.legend-item-compact {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.875rem;
  color: #475569;
  font-weight: 500;
}

.order-health-metrics {
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
  justify-content: center;
  align-items: center;
}

.health-metric {
  display: flex;
  flex-direction: column;
  gap: 0.375rem;
  text-align: center;
  width: 100%;
}

.health-metric-label {
  font-size: 0.688rem;
  color: #64748b;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.health-metric-value {
  font-size: 1.75rem;
  font-weight: 700;
  color: #0f172a;
  letter-spacing: -0.025em;
}

.metric-good {
  color: #10b981;
}

.metric-warning {
  color: #f59e0b;
}

.metric-bad {
  color: #ef4444;
}

.horizontal-bar-chart {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
  padding: 0 1rem;
}

.h-bar-item {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.h-bar-label {
  width: 120px;
  min-width: 120px;
  font-size: 0.875rem;
  font-weight: 600;
  color: #475569;
  flex-shrink: 0;
}

.h-bar-container {
  flex: 1;
  height: 32px;
  background: #f8fafc;
  border-radius: 6px;
  overflow: hidden;
}

.h-bar {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  padding-right: 0.75rem;
  transition: width 0.6s ease;
}

.h-bar-value {
  font-size: 0.813rem;
  font-weight: 700;
  color: white;
}

.line-chart {
  display: flex;
  gap: 1.5rem;
  height: 280px;
}

.line-y-axis {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding-right: 1rem;
  font-size: 0.75rem;
  color: #64748b;
  border-right: 1px solid #e2e8f0;
}

.line-chart-area {
  flex: 1;
  display: flex;
  align-items: flex-end;
  justify-content: space-around;
  gap: 0.5rem;
}

.line-bar-group {
  display: flex;
  flex-direction: column;
  align-items: center;
  flex: 1;
  max-width: 80px;
  gap: 0.5rem;
}

.line-bar-wrapper {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
  align-items: center;
}

.line-bar {
  width: 100%;
  max-width: 60px;
  min-height: 8px;
  background: #3b82f6;
  border-radius: 6px 6px 0 0;
  transition: all 0.3s ease;
  cursor: pointer;
  box-shadow: 0 2px 4px rgba(59, 130, 246, 0.3);
}

.line-bar.empty-bar {
  background: #e2e8f0;
  box-shadow: none;
  min-height: 4px;
}

.line-bar:hover {
  background: #2563eb;
  transform: scaleY(1.05);
}

.line-bar.empty-bar:hover {
  background: #cbd5e1;
  transform: none;
}

.line-bar-label {
  font-size: 0.75rem;
  font-weight: 600;
  color: #64748b;
  white-space: nowrap;
}

.no-data {
  padding: 2rem;
  text-align: center;
  color: #64748b;
  font-size: 0.875rem;
}

.no-backlog {
  padding: 3rem;
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1rem;
}

.success-icon {
  width: 48px;
  height: 48px;
  color: #10b981;
}

.no-backlog-text {
  font-size: 1.125rem;
  color: #10b981;
  font-weight: 600;
  margin: 0;
}

.clickable-row {
  cursor: pointer;
  transition: background-color 0.15s ease;
}

.clickable-row:hover {
  background: #eff6ff !important;
}

/* Tasks Card Styles */
.tasks-card {
  margin-bottom: 2rem;
}

.tasks-content {
  padding: 1.5rem;
}

.task-input-container {
  display: flex;
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.task-input {
  flex: 1;
  padding: 0.75rem;
  border: 2px solid #e2e8f0;
  border-radius: 8px;
  font-size: 0.95rem;
  transition: border-color 0.2s ease;
}

.task-input:focus {
  border-color: #667eea;
}

.task-add-btn {
  padding: 0.75rem 1.5rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition:
    transform 0.2s ease,
    opacity 0.2s ease;
}

.task-add-btn:hover:not(:disabled) {
  transform: translateY(-2px);
}

.task-add-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.no-tasks {
  text-align: center;
  padding: 2rem;
  color: #64748b;
  font-style: italic;
}

.tasks-list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.task-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.75rem;
  background: #f8fafc;
  border-radius: 8px;
  border: 2px solid transparent;
  transition: all 0.2s ease;
}

.task-item:hover {
  border-color: #e2e8f0;
  background: white;
}

.task-item.completed {
  opacity: 0.6;
}

.task-item.completed .task-text {
  text-decoration: line-through;
  color: #64748b;
}

.task-checkbox {
  width: 20px;
  height: 20px;
  cursor: pointer;
  accent-color: #667eea;
}

.task-text {
  flex: 1;
  cursor: pointer;
  user-select: none;
  color: #0f172a;
  font-size: 0.95rem;
}

.task-delete-btn {
  width: 28px;
  height: 28px;
  background: #ef4444;
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 1.25rem;
  line-height: 1;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0;
}

.task-delete-btn:hover {
  background: #dc2626;
  transform: scale(1.1);
}

.po-button {
  padding: 0.5rem 1rem;
  border: none;
  border-radius: 6px;
  font-size: 0.813rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s ease;
  white-space: nowrap;
}

.po-button.create {
  background: #3b82f6;
  color: white;
}

.po-button.create:hover {
  background: #2563eb;
  transform: translateY(-1px);
  box-shadow: 0 2px 4px rgba(59, 130, 246, 0.3);
}

.po-button.view {
  background: #64748b;
  color: white;
}

.po-button.view:hover {
  background: #475569;
  transform: translateY(-1px);
  box-shadow: 0 2px 4px rgba(100, 116, 139, 0.3);
}
</style>
