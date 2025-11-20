import axios from 'axios'

export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000/api/v1'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  withCredentials: false,
})

api.interceptors.request.use(
  (config) => {
    // TEMPORARY: Skip auth if disabled
    const disableAuth = import.meta.env.VITE_DISABLE_AUTH === 'true' || window.__disable_auth === true
    if (!disableAuth) {
      const token = window.localStorage.getItem('FIREBASE_ID_TOKEN')
      if (token) {
        config.headers.Authorization = `Bearer ${token}`
      }
    }
    const tenant = window.localStorage.getItem('APP_TENANT')
    if (tenant) {
      config.headers['X-App-Tenant'] = tenant
    }
    return config
  },
  (error) => Promise.reject(error),
)

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      window.localStorage.removeItem('FIREBASE_ID_TOKEN')
    }
    return Promise.reject(error)
  },
)

const unwrap = (promise) => promise.then((response) => response.data)

export const clientsAPI = {
  list: (params = {}) => unwrap(api.get('/clients/', { params })),
  get: (clientId) => unwrap(api.get(`/clients/${clientId}`)),
  create: (payload) => unwrap(api.post('/clients/', payload)),
  update: (clientId, payload) => unwrap(api.put(`/clients/${clientId}`, payload)),
  remove: (clientId) => unwrap(api.delete(`/clients/${clientId}`)),
  // Aliases for store compatibility
  getClients: (params = {}) => unwrap(api.get('/clients/', { params })),
  createClient: (payload) => unwrap(api.post('/clients/', payload)),
  updateClient: (clientId, payload) => unwrap(api.put(`/clients/${clientId}`, payload)),
  deleteClient: (clientId) => unwrap(api.delete(`/clients/${clientId}`)),
}

export const projectsAPI = {
  list: (params = {}) => unwrap(api.get('/projects/', { params })),
  get: (projectId) => unwrap(api.get(`/projects/${projectId}`)),
  create: (payload) => unwrap(api.post('/projects/', payload)),
  update: (projectId, payload) => unwrap(api.put(`/projects/${projectId}`, payload)),
  remove: (projectId) => unwrap(api.delete(`/projects/${projectId}`)),
  // Aliases for store compatibility
  getProjects: (params = {}) => unwrap(api.get('/projects/', { params })),
  getProject: (projectId) => unwrap(api.get(`/projects/${projectId}`)),
  createProject: (payload) => unwrap(api.post('/projects/', payload)),
  updateProject: (projectId, payload) => unwrap(api.put(`/projects/${projectId}`, payload)),
  deleteProject: (projectId) => unwrap(api.delete(`/projects/${projectId}`)),
}

export const rackAPI = {
  calculate: (rowConfig) => unwrap(api.post('/rack/calculate/', rowConfig)),
  calculateFull: (rowOrder) => unwrap(api.post('/rack/calculate/full/', rowOrder)),
}

export const calculationsAPI = {
  calculateProject: (projectId) => unwrap(api.post('/calculations/calculate', { project_id: projectId })),
}

export const drawingsAPI = {
  generateAll: (projectId) => unwrap(api.post(`/drawings/projects/${projectId}/generate-all`)),
}

const downloadFile = async (url, filename) => {
  const response = await api.get(url, { responseType: 'blob' })
  const blob = new Blob([response.data])
  const downloadUrl = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = downloadUrl
  link.download = filename
  document.body.appendChild(link)
  link.click()
  link.remove()
  URL.revokeObjectURL(downloadUrl)
}

export const filesAPI = {
  downloadExcel: (projectId) =>
    downloadFile(`/files/projects/${projectId}/excel`, `spec_${projectId}.xlsx`),
  downloadDxf: (projectId) =>
    downloadFile(`/files/projects/${projectId}/dxf`, `drawing_${projectId}.dxf`),
  downloadPdf: (projectId) =>
    downloadFile(`/files/projects/${projectId}/pdf`, `drawing_${projectId}.pdf`),
  downloadPng: (projectId) =>
    downloadFile(`/files/projects/${projectId}/png`, `drawing_${projectId}.png`),
}

export default api

