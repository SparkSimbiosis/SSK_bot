import { create } from 'zustand'
import { authAPI } from '../services/api'

const DEV_TOKEN = 'dev-token'
const DEV_USER = {
  id: 0,
  email: 'dev_user',
  full_name: 'Development User',
  plan: 'free',
  is_active: 'Y',
}

const useAuthStore = create((set) => {
  const setError = (message) => set({ error: message, loading: false })

  const login = async () => {
    set({ loading: true, error: null })
    try {
      const user = await authAPI.login()
      set({ user, token: DEV_TOKEN, loading: false })
      return user
    } catch (error) {
      console.warn('Login fallback to dev user', error)
      set({ user: DEV_USER, token: DEV_TOKEN, loading: false })
      return DEV_USER
    }
  }

  const register = async (payload) => {
    set({ loading: true, error: null })
    try {
      const user = await authAPI.register(payload)
      set({ user, token: DEV_TOKEN, loading: false })
      return user
    } catch (error) {
      console.warn('Register fallback to dev user', error)
      setError('Авторизация временно отключена, используем тестового пользователя')
      set({ user: DEV_USER, token: DEV_TOKEN })
      return DEV_USER
    }
  }

  const initialize = async () => {
    set({ loading: true, error: null })
    try {
      const user = await authAPI.me()
      set({ user, token: DEV_TOKEN, loading: false })
    } catch (error) {
      console.warn('Initialize fallback to dev user', error)
      set({ user: DEV_USER, token: DEV_TOKEN, loading: false })
    }
  }

  const logout = () => {
    set({ user: null, token: null, loading: false })
  }

  return {
    user: DEV_USER,
    token: DEV_TOKEN,
    loading: false,
    error: null,
    initialize,
    login,
    register,
    logout,
    clearError: () => set({ error: null }),
  }
})

export default useAuthStore
