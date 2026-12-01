import { createApp, watch } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import App from './App.vue'
import { useI18n } from './composables/useI18n'
import ChartDataTable from './components/ChartDataTable.vue'

const routes = [
  { path: '/', component: () => import('./views/Dashboard.vue'), meta: { titleKey: 'nav.overview' } },
  { path: '/inventory', component: () => import('./views/Inventory.vue'), meta: { titleKey: 'nav.inventory' } },
  { path: '/orders', component: () => import('./views/Orders.vue'), meta: { titleKey: 'nav.orders' } },
  { path: '/demand', component: () => import('./views/Demand.vue'), meta: { titleKey: 'nav.demandForecast' } },
  { path: '/restocking', component: () => import('./views/Restocking.vue'), meta: { titleKey: 'nav.restocking' } },
  { path: '/spending', component: () => import('./views/Spending.vue'), meta: { titleKey: 'nav.finance' } },
  { path: '/reports', component: () => import('./views/Reports.vue'), meta: { titleKey: 'nav.reports' } }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

const { t, currentLocale } = useI18n()

// Keep <html lang> and the per-route document title in sync with the locale
const updateTitle = () => {
  const key = router.currentRoute.value.meta?.titleKey
  const app = t('pageTitle.app')
  document.title = key ? `${t(key)} | ${app}` : app
}

watch(
  currentLocale,
  (locale) => {
    document.documentElement.lang = locale
    updateTitle()
  },
  { immediate: true }
)

router.afterEach(updateTitle)

const app = createApp(App)
app.use(router)
app.component('ChartDataTable', ChartDataTable)
app.mount('#app')
