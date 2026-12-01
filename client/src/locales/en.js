export default {
  // Navigation
  nav: {
    overview: 'Overview',
    inventory: 'Inventory',
    orders: 'Orders',
    finance: 'Finance',
    demandForecast: 'Demand Forecast',
    restocking: 'Restocking',
    reports: 'Reports',
    menu: 'Menu',
    primary: 'Main navigation',
    companyName: 'Catalyst Components',
    subtitle: 'Inventory Management System'
  },

  // Dashboard
  dashboard: {
    title: 'Overview',
    kpi: {
      title: 'Key Performance Indicators',
      inventoryTurnover: 'Inventory Turnover Rate',
      ordersFulfilled: 'Orders Fulfilled',
      orderFillRate: 'Order Fill Rate',
      revenue: 'Revenue (Orders)',
      revenueYTD: 'Revenue (Orders) YTD',
      revenueMTD: 'Revenue (Orders) MTD',
      avgProcessingTime: 'Avg Processing Time (Days)',
      goal: 'Goal'
    },
    summary: {
      title: 'Summary'
    },
    orderHealth: {
      title: 'Order Health',
      totalOrders: 'Total Orders',
      revenue: 'Revenue',
      avgOrderValue: 'Avg Order Value',
      onTimeRate: 'On-Time Rate',
      avgFulfillmentDays: 'Avg Fulfillment (Days)',
      total: 'Total'
    },
    ordersByMonth: {
      title: 'Orders by Month'
    },
    inventoryValue: {
      title: 'Inventory Value by Category'
    },
    inventoryShortages: {
      viewDetails: 'View shortage details for order {order}',
      title: 'Inventory Shortages',
      noShortages: 'No inventory shortages - all orders can be fulfilled!',
      noData: 'No inventory data for selected filters',
      orderId: 'Order ID',
      sku: 'SKU',
      itemName: 'Item Name',
      quantityNeeded: 'Quantity Needed',
      quantityAvailable: 'Quantity Available',
      shortage: 'Shortage',
      daysDelayed: 'Days Delayed',
      priority: 'Priority',
      unitsShort: 'units short',
      days: 'days'
    },
    topProducts: {
      viewDetails: 'View details for {name}',
      title: 'Top Products by Revenue',
      sku: 'SKU',
      product: 'Product',
      category: 'Category',
      warehouse: 'Warehouse',
      stockStatus: 'Stock Status',
      revenue: 'Revenue',
      unitsOrdered: 'Units Ordered',
      firstOrder: 'First Order',
      inStock: 'In Stock',
      lowStock: 'Low Stock'
    }
  },

  // Inventory
  inventory: {
    viewDetails: 'View details for {sku}',
    title: 'Inventory',
    description: 'Track and manage all inventory items',
    stockLevels: 'Stock Levels',
    skus: 'SKUs',
    searchPlaceholder: 'Search by item name...',
    searchLabel: 'Search inventory',
    clearSearch: 'Clear search',
    totalItems: 'Total Items',
    totalValue: 'Total Value',
    lowStockItems: 'Low Stock Items',
    warehouses: 'Warehouses',
    table: {
      sku: 'SKU',
      itemName: 'Item Name',
      name: 'Name',
      category: 'Category',
      warehouse: 'Warehouse',
      quantity: 'Quantity',
      quantityOnHand: 'Quantity on Hand',
      reorderPoint: 'Reorder Point',
      unitCost: 'Unit Cost',
      unitPrice: 'Unit Price',
      totalValue: 'Total Value',
      location: 'Location',
      status: 'Status'
    }
  },

  // Orders
  orders: {
    title: 'Orders',
    description: 'View and manage customer orders',
    allOrders: 'All Orders',
    totalOrders: 'Total Orders',
    totalRevenue: 'Total Revenue',
    avgOrderValue: 'Avg Order Value',
    onTimeDelivery: 'On-Time Delivery',
    itemsCount: '{count} items',
    quantity: 'Qty',
    submitted: {
      title: 'Submitted Orders',
      empty: 'No restocking orders have been submitted yet',
      orderNumber: 'Order #',
      submitted: 'Submitted',
      items: 'Items',
      total: 'Total',
      leadTime: 'Lead Time',
      expectedDelivery: 'Expected Delivery',
      status: 'Status',
      statusSubmitted: 'Submitted',
      days: '{count} days'
    },
    table: {
      orderNumber: 'Order Number',
      orderId: 'Order ID',
      orderDate: 'Order Date',
      date: 'Date',
      customer: 'Customer',
      category: 'Category',
      warehouse: 'Warehouse',
      items: 'Items',
      value: 'Value',
      totalValue: 'Total Value',
      status: 'Status',
      expectedDelivery: 'Expected Delivery',
      actualDelivery: 'Actual Delivery'
    }
  },

  // Restocking
  restocking: {
    title: 'Restocking',
    description: 'Plan replenishment orders based on demand forecasts and your budget',
    budgetTitle: 'Restocking Budget',
    budgetLabel: 'Budget',
    stats: {
      budget: 'Budget',
      plannedCost: 'Planned Cost',
      remainingBudget: 'Remaining Budget',
      maxLeadTime: 'Max Lead Time'
    },
    days: '{count} days',
    recommendations: 'Recommended Items',
    table: {
      sku: 'SKU',
      item: 'Item',
      trend: 'Trend',
      demandGap: 'Demand Gap',
      quantity: 'Qty',
      unitCost: 'Unit Cost',
      lineTotal: 'Line Total',
      leadTime: 'Lead Time'
    },
    empty: 'No items fit within this budget',
    placeOrder: 'Place Order',
    placing: 'Placing...',
    loadError: 'Failed to load recommendations',
    orderError: 'Failed to place order',
    confirmOrder: {
      title: 'Confirm restocking order',
      message: 'This commits spend and cannot be undone.',
      lineItems: 'Line items',
      total: 'Order total',
      confirm: 'Confirm Order'
    },
    confirmation: {
      title: 'Order placed',
      orderNumber: 'Order number',
      expectedDelivery: 'Expected delivery',
      viewOrders: 'View in Orders'
    }
  },

  // Finance/Spending
  finance: {
    viewTransaction: 'View details for transaction {id}',
    viewMonthCosts: 'View cost breakdown for {month}, total {total}',
    title: 'Finance Dashboard',
    description: 'Track revenue, costs, and financial performance',
    totalRevenue: 'Total Revenue',
    totalCosts: 'Total Costs',
    netProfit: 'Net Profit',
    avgOrderValue: 'Avg Order Value',
    fromOrders: 'From {count} orders',
    costBreakdown: 'Procurement + Operational + Labor + Overhead',
    margin: 'margin',
    perOrderRevenue: 'Per order revenue',
    revenueVsCosts: {
      title: 'Monthly Revenue vs Costs',
      revenue: 'Revenue',
      costs: 'Total Costs'
    },
    monthlyCostFlow: {
      title: 'Monthly Cost Flow',
      procurement: 'Procurement',
      operational: 'Operational',
      labor: 'Labor',
      overhead: 'Overhead'
    },
    categorySpending: {
      title: 'Spending by Category',
      ofTotal: 'of total'
    },
    transactions: {
      title: 'Recent Transactions',
      id: 'ID',
      description: 'Description',
      vendor: 'Vendor',
      date: 'Date',
      amount: 'Amount'
    }
  },

  // Demand Forecast
  demand: {
    title: 'Demand Forecast',
    description: 'Analyze demand trends and forecasts',
    increasingDemand: 'Increasing Demand',
    stableDemand: 'Stable Demand',
    decreasingDemand: 'Decreasing Demand',
    itemsCount: '{count} items',
    more: 'more...',
    demandForecasts: 'Demand Forecasts',
    table: {
      sku: 'SKU',
      itemName: 'Item Name',
      currentDemand: 'Current Demand',
      forecastedDemand: 'Forecasted Demand',
      change: 'Change',
      trend: 'Trend',
      period: 'Period'
    }
  },

  // Filters
  filters: {
    timePeriod: 'Time Period',
    location: 'Location',
    category: 'Category',
    orderStatus: 'Order Status',
    all: 'All',
    allMonths: 'All Months',
    reset: 'Reset all filters'
  },

  // Statuses
  status: {
    delivered: 'Delivered',
    shipped: 'Shipped',
    processing: 'Processing',
    backordered: 'Backordered',
    inStock: 'In Stock',
    lowStock: 'Low Stock',
    adequate: 'Adequate'
  },

  // Trends
  trends: {
    increasing: 'increasing',
    stable: 'stable',
    decreasing: 'decreasing'
  },

  // Priority
  priority: {
    high: 'High',
    medium: 'Medium',
    low: 'Low'
  },

  // Categories
  categories: {
    circuitBoards: 'Circuit Boards',
    sensors: 'Sensors',
    actuators: 'Actuators',
    controllers: 'Controllers',
    powerSupplies: 'Power Supplies'
  },

  // Spending Categories
  spendingCategories: {
    rawMaterials: 'Raw Materials',
    components: 'Components',
    equipment: 'Equipment',
    consumables: 'Consumables'
  },

  // Warehouses
  warehouses: {
    sanFrancisco: 'San Francisco',
    london: 'London',
    tokyo: 'Tokyo'
  },

  // Reports
  reports: {
    title: 'Performance Reports',
    description: 'View quarterly performance metrics and monthly trends',
    empty: 'No report data available for the selected filters',
    quarterly: {
      title: 'Quarterly Performance',
      quarter: 'Quarter',
      totalOrders: 'Total Orders',
      totalRevenue: 'Total Revenue',
      avgOrderValue: 'Avg Order Value',
      fulfillmentRate: 'Fulfillment Rate'
    },
    trend: {
      title: 'Monthly Revenue Trend'
    },
    mom: {
      title: 'Month-over-Month Analysis',
      month: 'Month',
      orders: 'Orders',
      revenue: 'Revenue',
      change: 'Change',
      growthRate: 'Growth Rate'
    },
    stats: {
      totalRevenue: 'Total Revenue (YTD)',
      avgMonthlyRevenue: 'Avg Monthly Revenue',
      totalOrders: 'Total Orders (YTD)',
      bestQuarter: 'Best Performing Quarter'
    }
  },

  // Page titles (document.title)
  pageTitle: {
    app: 'Inventory'
  },

  // Backlog
  backlog: {
    title: 'Backlog Management',
    description: 'Track and resolve inventory shortages',
    loading: 'Loading backlog...',
    highPriority: 'High Priority',
    mediumPriority: 'Medium Priority',
    lowPriority: 'Low Priority',
    totalItems: 'Total Backlog Items',
    itemsTitle: 'Backlog Items',
    empty: 'No backlog items - all orders can be fulfilled!',
    orderId: 'Order ID',
    sku: 'SKU',
    itemName: 'Item Name',
    quantityNeeded: 'Quantity Needed',
    quantityAvailable: 'Quantity Available',
    shortage: 'Shortage',
    daysDelayed: 'Days Delayed',
    priority: 'Priority',
    unitsShort: '{count} units short',
    days: '{count} days'
  },

  // Months
  months: {
    jan: 'Jan',
    feb: 'Feb',
    mar: 'Mar',
    apr: 'Apr',
    may: 'May',
    jun: 'Jun',
    jul: 'Jul',
    aug: 'Aug',
    sep: 'Sep',
    oct: 'Oct',
    nov: 'Nov',
    dec: 'Dec',
    january: 'January',
    february: 'February',
    march: 'March',
    april: 'April',
    june: 'June',
    july: 'July',
    august: 'August',
    september: 'September',
    october: 'October',
    november: 'November',
    december: 'December'
  },

  // Profile Menu
  profile: {
    menuLabel: 'Account menu',
    profileDetails: 'Profile Details',
    myTasks: 'My Tasks',
    logout: 'Logout'
  },

  // Profile Details Modal
  profileDetails: {
    title: 'Profile Details',
    email: 'Email',
    department: 'Department',
    location: 'Location',
    phone: 'Phone',
    joinDate: 'Join Date',
    employeeId: 'Employee ID',
    close: 'Close'
  },

  // Tasks Modal
  tasks: {
    title: 'My Tasks',
    taskTitle: 'Task Title',
    taskTitlePlaceholder: 'Enter task title...',
    priority: 'Priority',
    dueDate: 'Due Date',
    addTask: 'Add Task',
    noTasks: 'No tasks yet. Add your first task above!'
  },

  // Language
  language: {
    label: 'Language',
    english: 'English',
    japanese: 'Japanese',
    selectLanguage: 'Select Language'
  },

  // Purchase orders
  purchaseOrder: {
    createButton: 'Create PO',
    viewButton: 'View PO',
    createTitle: 'Create Purchase Order',
    viewTitle: 'Purchase Order Details',
    shortage: 'Shortage',
    units: 'units',
    supplierName: 'Supplier Name',
    quantity: 'Quantity',
    unitCost: 'Unit Cost',
    total: 'Total',
    expectedDeliveryDate: 'Expected Delivery Date',
    notes: 'Notes (optional)',
    poId: 'PO ID',
    status: 'Status',
    createdDate: 'Created Date',
    submit: 'Create Purchase Order',
    submitting: 'Creating...',
    loading: 'Loading purchase order...',
    loadFailed: 'Failed to load purchase order',
    createFailed: 'Failed to create purchase order',
    errors: {
      supplierRequired: 'Supplier name is required',
      quantityInvalid: 'Quantity must be a whole number of at least 1',
      unitCostInvalid: 'Unit cost must be greater than 0',
      dateRequired: 'Expected delivery date is required',
      datePast: 'Expected delivery date must be today or later'
    }
  },

  // Common
  common: {
    loading: 'Loading...',
    error: 'Error',
    loadError: 'Could not load this data. Please try again.',
    retry: 'Retry',
    networkError: 'Unable to reach the server. Check your connection and try again.',
    noData: 'No data available',
    viewDetails: 'View Details',
    close: 'Close',
    save: 'Save',
    cancel: 'Cancel',
    search: 'Search',
    filter: 'Filter',
    export: 'Export',
    items: 'items',
    updating: 'Updating...'
  },

  // Toasts
  toast: {
    dismiss: 'Dismiss notification',
    taskAddFailed: 'Could not add the task. Please try again.',
    taskDeleteFailed: 'Could not delete the task. Please try again.',
    taskToggleFailed: 'Could not update the task. Please try again.',
    poCreated: 'Purchase order {id} created for {order}.'
  },

  // Empty states
  emptyState: {
    inventoryFilters: 'No inventory items match the current filters.',
    inventorySearch: 'No inventory items match "{query}".',
    demandFilters: 'No demand forecasts match the current filters.',
    clearSearch: 'Clear search'
  },

  // Chart text alternatives
  chartA11y: {
    status: 'Status',
    orders: 'Orders',
    month: 'Month'
  }
}
