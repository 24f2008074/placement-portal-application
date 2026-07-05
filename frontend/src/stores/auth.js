import { defineStore } from 'pinia'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: sessionStorage.getItem('token') || null,
    role: sessionStorage.getItem('role') || null,
  }),
  actions: {
    login(token, role) {
      this.token = token
      this.role = role
      sessionStorage.setItem('token', token)
      sessionStorage.setItem('role', role)
    },
    logout() {
      this.token = null
      this.role = null
      sessionStorage.removeItem('token')
      sessionStorage.removeItem('role')
    }
  },
  getters: {
    isAuthenticated: (state) => !!state.token,
    userRole: (state) => state.role
  }
})