import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'
import './styles.css'

// PrimeVue setup
import PrimeVue from 'primevue/config'
// Theme, core CSS and icons
// Use a dark theme to match app look
import 'primevue/resources/themes/lara-dark-blue/theme.css'
import 'primevue/resources/primevue.min.css'
import 'primeicons/primeicons.css'
// Custom overrides to blend PrimeVue with our dark palette
import './primevue-overrides.css'

const app = createApp(App)
app.use(createPinia())
app.use(router)
app.use(PrimeVue)
app.mount('#app')
