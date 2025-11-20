import { create } from 'zustand'
import { projectsAPI, calculationsAPI, drawingsAPI } from '../services/api'

const extractErrorMessage = (error) => error.response?.data?.detail || error.message || 'Ошибка'

const useProjectStore = create((set, get) => ({
  projects: [],
  currentProject: null,
  loading: false,
  error: null,
  calculationResult: null,

  fetchProjects: async () => {
    set({ loading: true, error: null })
    try {
      const projects = await projectsAPI.getProjects()
      set({ projects, loading: false })
    } catch (error) {
      set({ error: extractErrorMessage(error), loading: false })
    }
  },

  fetchProject: async (id) => {
    set({ loading: true, error: null })
    try {
      const project = await projectsAPI.getProject(id)
      set({ currentProject: project, loading: false })
      return project
    } catch (error) {
      const message = extractErrorMessage(error)
      set({ error: message, loading: false })
      throw error
    }
  },

  createProject: async (projectData) => {
    set({ loading: true, error: null })
    try {
      const project = await projectsAPI.createProject(projectData)
      set((state) => ({
        projects: [...state.projects, project],
        currentProject: project,
        loading: false
      }))
      return project
    } catch (error) {
      const message = extractErrorMessage(error)
      set({ error: message, loading: false })
      throw error
    }
  },

  updateProject: async (id, projectData) => {
    set({ loading: true, error: null })
    try {
      const project = await projectsAPI.updateProject(id, projectData)
      set((state) => ({
        projects: state.projects.map((p) => (p.id === id ? project : p)),
        currentProject: project,
        loading: false
      }))
      return project
    } catch (error) {
      const message = extractErrorMessage(error)
      set({ error: message, loading: false })
      throw error
    }
  },

  deleteProject: async (id) => {
    set({ loading: true, error: null })
    try {
      await projectsAPI.deleteProject(id)
      set((state) => ({
        projects: state.projects.filter((p) => p.id !== id),
        currentProject: state.currentProject?.id === id ? null : state.currentProject,
        loading: false
      }))
    } catch (error) {
      const message = extractErrorMessage(error)
      set({ error: message, loading: false })
      throw error
    }
  },

  calculateProject: async (projectId) => {
    set({ loading: true, error: null })
    try {
      const result = await calculationsAPI.calculateProject(projectId)
      const project = await projectsAPI.getProject(projectId)
      set((state) => ({
        projects: state.projects.map((p) => (p.id === projectId ? project : p)),
        currentProject: project,
        calculationResult: result,
        loading: false
      }))
      return result
    } catch (error) {
      const message = extractErrorMessage(error)
      set({ error: message, loading: false })
      throw error
    }
  },

  generateAllDrawings: async (projectId) => {
    set({ loading: true, error: null })
    try {
      const result = await drawingsAPI.generateAll(projectId)
      const project = await projectsAPI.getProject(projectId)
      set((state) => ({
        projects: state.projects.map((p) => (p.id === projectId ? project : p)),
        currentProject: project,
        loading: false
      }))
      return result
    } catch (error) {
      const message = extractErrorMessage(error)
      set({ error: message, loading: false })
      throw error
    }
  },

  clearError: () => set({ error: null }),
  clearCurrentProject: () => set({ currentProject: null, calculationResult: null }),
}))

export default useProjectStore

