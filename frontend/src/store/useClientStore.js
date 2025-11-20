import { create } from 'zustand'
import { clientsAPI } from '../services/api'

const extractErrorMessage = (error) => error.response?.data?.detail || error.message || 'Ошибка'

const useClientStore = create((set, get) => ({
  clients: [],
  loading: false,
  error: null,

  fetchClients: async () => {
    set({ loading: true, error: null })
    try {
      const clients = await clientsAPI.getClients()
      set({ clients, loading: false })
      return clients
    } catch (error) {
      set({ error: extractErrorMessage(error), loading: false })
      throw error
    }
  },

  createClient: async (clientData) => {
    set({ loading: true, error: null })
    try {
      const client = await clientsAPI.createClient(clientData)
      set((state) => ({
        clients: [...state.clients, client],
        loading: false,
      }))
      return client
    } catch (error) {
      const message = extractErrorMessage(error)
      set({ error: message, loading: false })
      throw error
    }
  },

  updateClient: async (clientId, clientData) => {
    set({ loading: true, error: null })
    try {
      const client = await clientsAPI.updateClient(clientId, clientData)
      set((state) => ({
        clients: state.clients.map((item) => (item.id === client.id ? client : item)),
        loading: false,
      }))
      return client
    } catch (error) {
      const message = extractErrorMessage(error)
      set({ error: message, loading: false })
      throw error
    }
  },

  deleteClient: async (clientId) => {
    set({ loading: true, error: null })
    try {
      await clientsAPI.deleteClient(clientId)
      set((state) => ({
        clients: state.clients.filter((item) => item.id !== clientId),
        loading: false,
      }))
    } catch (error) {
      const message = extractErrorMessage(error)
      set({ error: message, loading: false })
      throw error
    }
  },
}))

export default useClientStore


