import { reactive, watch } from 'vue'

export const auth = reactive({
  isLoggedIn: localStorage.getItem('isLoggedIn') === 'true',
  user: localStorage.getItem('user') || null,
  login(username) {
    this.isLoggedIn = true
    this.user = username
    localStorage.setItem('isLoggedIn', 'true')
    localStorage.setItem('user', username)
  },
  logout() {
    this.isLoggedIn = false
    this.user = null
    localStorage.removeItem('isLoggedIn')
    localStorage.removeItem('user')
  }
})

export const theme = reactive({
  current: localStorage.getItem('portfolio-theme') || 'dark',
  set(name) {
    this.current = name
    localStorage.setItem('portfolio-theme', name)
    document.documentElement.setAttribute('data-theme', name)
  },
  init() {
    document.documentElement.setAttribute('data-theme', this.current)
  }
})
