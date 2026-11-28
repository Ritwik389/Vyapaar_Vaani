import { createRouter, createWebHashHistory } from 'vue-router'
import KhataView from './views/KhataView.vue'
import StockView from './views/StockView.vue'
import AuditView from './views/AuditView.vue'
import ReportView from './views/ReportView.vue'
import CustomerView from './views/CustomerView.vue'

// Hash routing, so FastAPI only has to serve one page and Mitthu can push routes by name.
export default createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/', name: 'khata', component: KhataView },
    { path: '/stock', name: 'stock', component: StockView },
    { path: '/audit', name: 'audit', component: AuditView },
    { path: '/report', name: 'report', component: ReportView },
    { path: '/customer/:id', name: 'customer', component: CustomerView, props: true }
  ]
})
