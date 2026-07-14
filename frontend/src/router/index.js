import { createRouter, createWebHistory } from 'vue-router'
import Home from '@/views/Home.vue'
import Speakers from '@/views/Speakers.vue'
import HistoryView from '@/views/HistoryView.vue'
import AboutView from '@/views/AboutView.vue'

const routes = [
  { path: '/', component: Home },
  { path: '/speakers', component: Speakers },
  { path: '/history', component: HistoryView },
  { path: '/about', component: AboutView }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
