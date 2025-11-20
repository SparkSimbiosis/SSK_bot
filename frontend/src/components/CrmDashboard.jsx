import { useCallback, useEffect, useMemo, useState } from 'react'
import {
  getApp,
  getApps,
  initializeApp,
} from 'firebase/app'
import {
  collection,
  getFirestore,
  onSnapshot,
  query,
  where,
} from 'firebase/firestore'
import {
  getAuth,
  onAuthStateChanged,
  signInWithCustomToken,
} from 'firebase/auth'

const TABS = [
  { id: 'clients', label: 'Клієнти' },
  { id: 'projects', label: 'Проєкти' },
  { id: 'rows', label: 'Конфігуратор ряду' },
]

const initialClientForm = {
  name: '',
  contact_person: '',
  phone: '',
  email: '',
}

const initialProjectForm = {
  name: '',
  client_id: '',
  status: 'draft',
}

const emptySection = () => ({
  length_mm: '',
  qty: '',
  levels: '',
  shelf_load_kg: '',
})

const initialRowForm = {
  name: '',
  kind: 'CI50',
  depth_mm: '',
  upright_height_mm: '',
  row_quantity: '1',
  sections: [emptySection()],
}

const parseJwt = (token) => {
  if (!token) return null
  try {
    const base64Url = token.split('.')[1]
    const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/')
    const decoded = decodeURIComponent(
      atob(base64)
        .split('')
        .map((c) => `%${(`00${c.charCodeAt(0).toString(16)}`).slice(-2)}`)
        .join(''),
    )
    return JSON.parse(decoded)
  } catch (error) {
    console.error('Не вдалося розпарсити токен', error)
    return null
  }
}

const resolveFirebaseConfig = () => {
  const candidates = [
    window.__firebase_client_config,
    window.__firebase_web_config,
    window.__firebase_config,
  ]

  for (const candidate of candidates) {
    if (!candidate) continue
    if (typeof candidate === 'string') {
      try {
        const parsed = JSON.parse(candidate)
        if (parsed.apiKey) {
          return parsed
        }
      } catch (error) {
        console.warn('Помилка парсингу firebase конфігурації', error)
      }
    } else if (candidate.apiKey) {
      return candidate
    }
  }

  return null
}

const firebaseAppName = 'rack-crm-dashboard'

const formatDateTime = (value) => {
  if (!value) return ''
  if (typeof value.toDate === 'function') {
    return value.toDate().toLocaleString()
  }
  if (value instanceof Date) {
    return value.toLocaleString()
  }
  return value
}

const extractDocument = (doc) => {
  const data = doc.data()
  return {
    id: doc.id,
    ...data,
    created_at: data?.created_at ? formatDateTime(data.created_at) : null,
    updated_at: data?.updated_at ? formatDateTime(data.updated_at) : null,
  }
}

const buildApiHeaders = (token) => ({
  'Content-Type': 'application/json',
  Accept: 'application/json',
  Authorization: `Bearer ${token}`,
})

const CrmDashboard = () => {
  const [activeTab, setActiveTab] = useState('projects')
  // Check multiple sources for auth token
  const getInitialToken = () => {
    return (
      window.__initial_auth_token ||
      window.localStorage.getItem('FIREBASE_ID_TOKEN') ||
      ''
    )
  }
  const [authToken, setAuthToken] = useState(getInitialToken)
  const [appId] = useState(() => {
    // TEMPORARY: Use default app_id if auth is disabled
    const disableAuth = import.meta.env.VITE_DISABLE_AUTH === 'true' || window.__disable_auth === true
    return window.__app_id || import.meta.env.VITE_APP_ID || (disableAuth ? 'test-app-dev' : '')
  })
  const [userId, setUserId] = useState(() => {
    const token = getInitialToken()
    if (!token) return ''
    const payload = parseJwt(token)
    return payload?.uid || payload?.user_id || payload?.sub || ''
  })
  const [tokenInput, setTokenInput] = useState('')

  const [firebaseConfig] = useState(resolveFirebaseConfig)
  const [firebaseReady, setFirebaseReady] = useState(false)
  const [realtimeAvailable, setRealtimeAvailable] = useState(false)
  const [authError, setAuthError] = useState('')

  const [clients, setClients] = useState([])
  const [projects, setProjects] = useState([])
  const [rowConfigs, setRowConfigs] = useState([])

  const [clientsLoading, setClientsLoading] = useState(false)
  const [projectsLoading, setProjectsLoading] = useState(false)
  const [rowsLoading, setRowsLoading] = useState(false)
  const [calculationLoading, setCalculationLoading] = useState(false)

  const [selectedProjectId, setSelectedProjectId] = useState('')
  const [calculationResults, setCalculationResults] = useState([])
  const [notification, setNotification] = useState('')

  const [clientForm, setClientForm] = useState(initialClientForm)
  const [projectForm, setProjectForm] = useState(initialProjectForm)
  const [rowForm, setRowForm] = useState(initialRowForm)

  const apiFetch = useCallback(
    async (path, options = {}) => {
      // TEMPORARY: Allow API calls without token if auth is disabled
      const disableAuth = import.meta.env.VITE_DISABLE_AUTH === 'true' || window.__disable_auth === true
      if (!authToken && !disableAuth) throw new Error('Відсутній токен автентифікації')
      
      const headers = disableAuth && !authToken 
        ? { 'Content-Type': 'application/json', Accept: 'application/json' }
        : { ...buildApiHeaders(authToken || 'dev-token-bypass'), ...(options.headers || {}) }
      
      const response = await fetch(`/api/v1${path}`, {
        ...options,
        headers,
      })

      if (!response.ok) {
        const text = await response.text()
        throw new Error(text || 'Помилка API-запиту')
      }

      if (response.status === 204) {
        return null
      }

      return response.json()
    },
    [authToken],
  )

  const ensureFirebase = useCallback(() => {
    if (!firebaseConfig) {
      setAuthError('Не задана Firebase конфігурація (__firebase_client_config).')
      return null
    }

    try {
      if (getApps().length > 0) {
        try {
          return getApp(firebaseAppName)
        } catch {
          return getApps()[0]
        }
      }
      return initializeApp(firebaseConfig, firebaseAppName)
    } catch (error) {
      console.error('Помилка ініціалізації Firebase', error)
      setAuthError('Не вдалося ініціалізувати Firebase. Перевірте конфігурацію.')
      return null
    }
  }, [firebaseConfig])

  useEffect(() => {
    // TEMPORARY: Check if auth is disabled
    const disableAuth = import.meta.env.VITE_DISABLE_AUTH === 'true' || window.__disable_auth === true
    if (disableAuth) {
      const testUserId = 'test-user-dev'
      const dummyToken = 'dev-token-bypass'
      setUserId(testUserId)
      setAuthToken(dummyToken)
      window.__initial_auth_token = dummyToken
      return
    }
    
    // Check for token from localStorage on mount
    const storedToken = window.localStorage.getItem('FIREBASE_ID_TOKEN')
    const token = window.__initial_auth_token || storedToken
    if (token) {
      setAuthToken(token)
      if (storedToken && !window.__initial_auth_token) {
        // Save to window for consistency
        window.__initial_auth_token = storedToken
      }
      const payload = parseJwt(token)
      const extractedUserId = payload?.uid || payload?.user_id || payload?.sub
      if (extractedUserId) {
        setUserId(extractedUserId)
      }
    }
  }, [])

  const handleTokenSubmit = (e) => {
    e.preventDefault()
    if (!tokenInput.trim()) return
    const token = tokenInput.trim()
    window.localStorage.setItem('FIREBASE_ID_TOKEN', token)
    window.__initial_auth_token = token
    setAuthToken(token)
    const payload = parseJwt(token)
    const extractedUserId = payload?.uid || payload?.user_id || payload?.sub
    if (extractedUserId) {
      setUserId(extractedUserId)
    }
    setTokenInput('')
  }

  useEffect(() => {
    // TEMPORARY: Skip Firebase if auth is disabled
    const disableAuth = import.meta.env.VITE_DISABLE_AUTH === 'true' || window.__disable_auth === true
    if (disableAuth) {
      // Set ready state without Firebase
      setFirebaseReady(true)
      setRealtimeAvailable(true)
      return
    }
    
    const app = ensureFirebase()
    if (!app) return

    const auth = getAuth(app)
    const unsubscribe = onAuthStateChanged(auth, async (user) => {
      if (user) {
        setFirebaseReady(true)
        setRealtimeAvailable(true)
        if (!userId) {
          setUserId(user.uid)
        }
        // Get ID token and save to localStorage
        try {
          const idToken = await user.getIdToken()
          window.localStorage.setItem('FIREBASE_ID_TOKEN', idToken)
          if (!authToken) {
            setAuthToken(idToken)
            window.__initial_auth_token = idToken
          }
        } catch (error) {
          console.error('Помилка отримання ID токена', error)
        }
      }
    })

    if (authToken && !auth.currentUser) {
      // Try to use token as custom token first
      signInWithCustomToken(auth, authToken)
        .then(async (userCredential) => {
          setFirebaseReady(true)
          setRealtimeAvailable(true)
          // Get ID token after sign in
          const idToken = await userCredential.user.getIdToken()
          window.localStorage.setItem('FIREBASE_ID_TOKEN', idToken)
          setAuthToken(idToken)
          window.__initial_auth_token = idToken
        })
        .catch((error) => {
          console.error('Не вдалося авторизуватись у Firebase з custom token', error)
          // If custom token fails, try to verify if it's an ID token
          // and use it directly
          const payload = parseJwt(authToken)
          if (payload && (payload.uid || payload.user_id || payload.sub)) {
            // It's an ID token, use it directly
            setFirebaseReady(true)
            setRealtimeAvailable(true)
            if (payload.uid) setUserId(payload.uid)
            else if (payload.user_id) setUserId(payload.user_id)
            else if (payload.sub) setUserId(payload.sub)
          } else {
            setAuthError('Не вдалося авторизуватись у Firebase. Перевірте токен.')
            setRealtimeAvailable(false)
          }
        })
    } else if (auth.currentUser) {
      setFirebaseReady(true)
      setRealtimeAvailable(true)
    }

    return () => unsubscribe()
  }, [authToken, ensureFirebase, userId])

  useEffect(() => {
    // TEMPORARY: Skip Firestore if auth is disabled (will use API instead)
    const disableAuth = import.meta.env.VITE_DISABLE_AUTH === 'true' || window.__disable_auth === true
    if (disableAuth) {
      // Load clients via API instead of Firestore
      if (userId && appId) {
        setClientsLoading(true)
        apiFetch('/clients/', { method: 'GET' })
          .then((data) => {
            setClients(Array.isArray(data) ? data : [])
            setClientsLoading(false)
          })
          .catch((error) => {
            console.error('Помилка завантаження клієнтів', error)
            setClientsLoading(false)
          })
      }
      return
    }
    
    if (!firebaseReady || !realtimeAvailable || !userId || !appId) return
    setClientsLoading(true)

    const db = getFirestore(ensureFirebase())
    const clientsRef = collection(db, 'artifacts', appId, 'users', userId, 'clients')

    const unsubscribe = onSnapshot(
      clientsRef,
      (snapshot) => {
        const data = snapshot.docs.map(extractDocument)
        setClients(data)
        setClientsLoading(false)
      },
      (error) => {
        console.error('Помилка читання клієнтів', error)
        setClientsLoading(false)
        setRealtimeAvailable(false)
      },
    )

    return () => unsubscribe()
  }, [appId, ensureFirebase, firebaseReady, realtimeAvailable, userId, apiFetch])

  useEffect(() => {
    // TEMPORARY: Skip Firestore if auth is disabled (will use API instead)
    const disableAuth = import.meta.env.VITE_DISABLE_AUTH === 'true' || window.__disable_auth === true
    if (disableAuth) {
      // Load projects via API instead of Firestore
      if (userId && appId) {
        setProjectsLoading(true)
        apiFetch('/projects/', { method: 'GET' })
          .then((data) => {
            const projectsList = Array.isArray(data) ? data : []
            setProjects(projectsList)
            setProjectsLoading(false)
            if (!selectedProjectId && projectsList.length > 0) {
              setSelectedProjectId(projectsList[0].id)
            }
          })
          .catch((error) => {
            console.error('Помилка завантаження проєктів', error)
            setProjectsLoading(false)
          })
      }
      return
    }
    
    if (!firebaseReady || !realtimeAvailable || !userId || !appId) return
    setProjectsLoading(true)

    const db = getFirestore(ensureFirebase())
    const projectsRef = collection(db, 'artifacts', appId, 'users', userId, 'projects')

    const unsubscribe = onSnapshot(
      projectsRef,
      (snapshot) => {
        const data = snapshot.docs.map(extractDocument)
        setProjects(data)
        setProjectsLoading(false)
        if (!selectedProjectId && data.length > 0) {
          setSelectedProjectId(data[0].id)
        }
      },
      (error) => {
        console.error('Помилка читання проєктів', error)
        setProjectsLoading(false)
        setRealtimeAvailable(false)
      },
    )

    return () => unsubscribe()
  }, [appId, ensureFirebase, firebaseReady, realtimeAvailable, selectedProjectId, userId, apiFetch])

  useEffect(() => {
    // TEMPORARY: Skip Firestore if auth is disabled (will use API instead)
    const disableAuth = import.meta.env.VITE_DISABLE_AUTH === 'true' || window.__disable_auth === true
    if (disableAuth) {
      // Load row configs via API instead of Firestore
      if (userId && appId && selectedProjectId) {
        setRowsLoading(true)
        apiFetch(`/projects/${selectedProjectId}/rows/`, { method: 'GET' })
          .then((data) => {
            setRowConfigs(Array.isArray(data) ? data : [])
            setRowsLoading(false)
          })
          .catch((error) => {
            console.error('Помилка завантаження конфігурацій рядів', error)
            setRowsLoading(false)
          })
      }
      return
    }
    
    if (!firebaseReady || !realtimeAvailable || !userId || !appId || !selectedProjectId) return
    setRowsLoading(true)

    const db = getFirestore(ensureFirebase())
    const rowsRef = collection(db, 'artifacts', appId, 'users', userId, 'row_configs')
    const rowsQuery = query(rowsRef, where('project_id', '==', selectedProjectId))

    const unsubscribe = onSnapshot(
      rowsQuery,
      (snapshot) => {
        const data = snapshot.docs.map(extractDocument)
        setRowConfigs(data)
        setRowsLoading(false)
      },
      (error) => {
        console.error('Помилка читання конфігурацій рядів', error)
        setRowsLoading(false)
        setRealtimeAvailable(false)
      },
    )

    return () => unsubscribe()
  }, [appId, ensureFirebase, firebaseReady, realtimeAvailable, selectedProjectId, userId, apiFetch])

  const clientOptions = useMemo(() => clients.map((client) => ({ value: client.id, label: client.name })), [clients])
  const projectOptions = useMemo(() => projects.map((project) => ({ value: project.id, label: project.name })), [projects])

  const handleClientChange = (event) => {
    const { name, value } = event.target
    setClientForm((prev) => ({ ...prev, [name]: value }))
  }

  const handleProjectChange = (event) => {
    const { name, value } = event.target
    setProjectForm((prev) => ({ ...prev, [name]: value }))
  }

  const handleRowFieldChange = (event) => {
    const { name, value } = event.target
    setRowForm((prev) => ({ ...prev, [name]: value }))
  }

  const handleSectionChange = (index, field, value) => {
    setRowForm((prev) => {
      const sections = prev.sections.map((section, idx) => (idx === index ? { ...section, [field]: value } : section))
      return { ...prev, sections }
    })
  }

  const addSection = () => {
    setRowForm((prev) => ({ ...prev, sections: [...prev.sections, emptySection()] }))
  }

  const removeSection = (index) => {
    setRowForm((prev) => ({
      ...prev,
      sections: prev.sections.filter((_, idx) => idx !== index),
    }))
  }

  const notify = (message) => {
    setNotification(message)
    if (message) {
      setTimeout(() => setNotification(''), 4000)
    }
  }

  const handleCreateClient = async (event) => {
    event.preventDefault()
    try {
      await apiFetch('/clients', {
        method: 'POST',
        body: JSON.stringify(clientForm),
      })
      setClientForm(initialClientForm)
      notify('Клієнта створено успішно.')
    } catch (error) {
      console.error(error)
      notify(error.message || 'Не вдалося створити клієнта.')
    }
  }

  const handleCreateProject = async (event) => {
    event.preventDefault()
    if (!projectForm.client_id) {
      notify('Оберіть клієнта для проєкту.')
      return
    }

    try {
      await apiFetch('/projects', {
        method: 'POST',
        body: JSON.stringify(projectForm),
      })
      setProjectForm(initialProjectForm)
      notify('Проєкт створено успішно.')
    } catch (error) {
      console.error(error)
      notify(error.message || 'Не вдалося створити проєкт.')
    }
  }

  const handleCreateRow = async (event) => {
    event.preventDefault()
    if (!selectedProjectId) {
      notify('Оберіть проєкт для збереження ряду.')
      return
    }

    const preparedSections = rowForm.sections
      .filter((section) => section.length_mm && section.qty && section.levels && section.shelf_load_kg)
      .map((section) => ({
        length_mm: Number(section.length_mm),
        qty: Number(section.qty),
        levels: Number(section.levels),
        shelf_load_kg: Number(section.shelf_load_kg),
      }))

    if (preparedSections.length === 0) {
      notify('Додайте щонайменше одну валідну секцію.')
      return
    }

    const payload = {
      project_id: selectedProjectId,
      name: rowForm.name,
      kind: rowForm.kind,
      depth_mm: Number(rowForm.depth_mm),
      upright_height_mm: Number(rowForm.upright_height_mm),
      row_quantity: Number(rowForm.row_quantity) || 1,
      sections: preparedSections,
    }

    try {
      await apiFetch(`/projects/${selectedProjectId}/rows`, {
        method: 'POST',
        body: JSON.stringify(payload),
      })
      setRowForm(initialRowForm)
      notify('Конфігурацію ряду збережено.')
    } catch (error) {
      console.error(error)
      notify(error.message || 'Не вдалося зберегти конфігурацію.')
    }
  }

  const handleDeleteRow = async (rowId) => {
    if (!selectedProjectId) return
    try {
      await apiFetch(`/projects/${selectedProjectId}/rows/${rowId}`, {
        method: 'DELETE',
      })
      notify('Ряд видалено.')
    } catch (error) {
      console.error(error)
      notify(error.message || 'Не вдалося видалити ряд.')
    }
  }

  const handleCalculate = async () => {
    if (!rowConfigs.length) {
      notify('Немає конфігурацій для розрахунку.')
      return
    }

    setCalculationLoading(true)
    setCalculationResults([])

    try {
      const results = []
      for (const row of rowConfigs) {
        const payload = {
          project_id: row.project_id,
          name: row.name,
          kind: row.kind,
          depth_mm: Number(row.depth_mm),
          upright_height_mm: Number(row.upright_height_mm),
          row_quantity: Number(row.row_quantity) || 1,
          sections: row.sections.map((section) => ({
            length_mm: Number(section.length_mm),
            qty: Number(section.qty),
            levels: Number(section.levels),
            shelf_load_kg: Number(section.shelf_load_kg),
          })),
        }
        const response = await apiFetch('/rack/calculate/', {
          method: 'POST',
          body: JSON.stringify(payload),
        })
        results.push({ rowId: row.id, rowName: row.name || row.id, ...response })
      }
      setCalculationResults(results)
      notify('Розрахунок завершено.')
    } catch (error) {
      console.error(error)
      notify(error.message || 'Помилка під час розрахунку.')
    } finally {
      setCalculationLoading(false)
    }
  }

  const renderClientsTab = () => (
    <div className="space-y-6">
      <form onSubmit={handleCreateClient} className="bg-white rounded-lg shadow p-6 space-y-4">
        <h2 className="text-xl font-semibold text-gray-900">Додати клієнта</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">Назва компанії</label>
            <input
              required
              name="name"
              value={clientForm.name}
              onChange={handleClientChange}
              className="mt-1 w-full rounded-md border border-gray-300 px-3 py-2 shadow-sm focus:border-primary-500 focus:outline-none"
              placeholder="ТОВ «Логістик Тест»"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Контактна особа</label>
            <input
              name="contact_person"
              value={clientForm.contact_person}
              onChange={handleClientChange}
              className="mt-1 w-full rounded-md border border-gray-300 px-3 py-2 shadow-sm focus:border-primary-500 focus:outline-none"
              placeholder="Іван Іванович"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Телефон</label>
            <input
              name="phone"
              value={clientForm.phone}
              onChange={handleClientChange}
              className="mt-1 w-full rounded-md border border-gray-300 px-3 py-2 shadow-sm focus:border-primary-500 focus:outline-none"
              placeholder="+380441112233"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Email</label>
            <input
              type="email"
              name="email"
              value={clientForm.email}
              onChange={handleClientChange}
              className="mt-1 w-full rounded-md border border-gray-300 px-3 py-2 shadow-sm focus:border-primary-500 focus:outline-none"
              placeholder="client@example.com"
            />
          </div>
        </div>
        <button
          type="submit"
          className="inline-flex items-center justify-center rounded-md bg-primary-600 px-4 py-2 text-white shadow-sm hover:bg-primary-700"
        >
          Зберегти клієнта
        </button>
      </form>

      <div className="bg-white rounded-lg shadow overflow-hidden">
        <div className="px-6 py-4 border-b border-gray-200 flex items-center justify-between">
          <h3 className="text-lg font-semibold text-gray-900">Список клієнтів</h3>
          {clientsLoading && <span className="text-sm text-gray-500">Завантаження...</span>}
        </div>
        <ul className="divide-y divide-gray-100">
          {clients.map((client) => (
            <li key={client.id} className="px-6 py-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-medium text-gray-900">{client.name}</p>
                  <p className="text-sm text-gray-500">{client.contact_person || '—'}</p>
                </div>
                <div className="text-right text-sm text-gray-500">
                  <p>{client.phone || '—'}</p>
                  <p>{client.email || '—'}</p>
                </div>
              </div>
            </li>
          ))}
          {clients.length === 0 && !clientsLoading && (
            <li className="px-6 py-12 text-center text-gray-500">Клієнтів ще немає. Додайте першого клієнта вище.</li>
          )}
        </ul>
      </div>
    </div>
  )

  const renderProjectsTab = () => (
    <div className="space-y-6">
      <form onSubmit={handleCreateProject} className="bg-white rounded-lg shadow p-6 space-y-4">
        <h2 className="text-xl font-semibold text-gray-900">Новий проєкт</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="md:col-span-2">
            <label className="block text-sm font-medium text-gray-700">Назва проєкту</label>
            <input
              required
              name="name"
              value={projectForm.name}
              onChange={handleProjectChange}
              className="mt-1 w-full rounded-md border border-gray-300 px-3 py-2 shadow-sm focus:border-primary-500 focus:outline-none"
              placeholder="Проєкт склад"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Статус</label>
            <select
              name="status"
              value={projectForm.status}
              onChange={handleProjectChange}
              className="mt-1 w-full rounded-md border border-gray-300 px-3 py-2 shadow-sm focus:border-primary-500 focus:outline-none"
            >
              <option value="draft">Draft</option>
              <option value="active">Active</option>
              <option value="completed">Completed</option>
            </select>
          </div>
          <div className="md:col-span-3">
            <label className="block text-sm font-medium text-gray-700">Клієнт</label>
            <select
              required
              name="client_id"
              value={projectForm.client_id}
              onChange={handleProjectChange}
              className="mt-1 w-full rounded-md border border-gray-300 px-3 py-2 shadow-sm focus:border-primary-500 focus:outline-none"
            >
              <option value="">Оберіть клієнта</option>
              {clientOptions.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          </div>
        </div>
        <button
          type="submit"
          className="inline-flex items-center justify-center rounded-md bg-primary-600 px-4 py-2 text-white shadow-sm hover:bg-primary-700"
        >
          Створити проєкт
        </button>
      </form>

      <div className="bg-white rounded-lg shadow overflow-hidden">
        <div className="px-6 py-4 border-b border-gray-200 flex items-center justify-between">
          <h3 className="text-lg font-semibold text-gray-900">Проєкти</h3>
          {projectsLoading && <span className="text-sm text-gray-500">Завантаження...</span>}
        </div>
        <ul className="divide-y divide-gray-100">
          {projects.map((project) => (
            <li
              key={project.id}
              className={`px-6 py-4 cursor-pointer transition ${
                selectedProjectId === project.id ? 'bg-primary-50' : 'hover:bg-gray-50'
              }`}
              onClick={() => {
                setSelectedProjectId(project.id)
                setActiveTab('rows')
              }}
            >
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-medium text-gray-900">{project.name}</p>
                  <p className="text-sm text-gray-500">Статус: {project.status}</p>
                </div>
                <div className="text-right text-sm text-gray-500">
                  <p>Клієнт: {clients.find((client) => client.id === project.client_id)?.name || '—'}</p>
                  <p>Створено: {project.created_at || '—'}</p>
                </div>
              </div>
            </li>
          ))}
          {projects.length === 0 && !projectsLoading && (
            <li className="px-6 py-12 text-center text-gray-500">Створіть перший проєкт, щоб продовжити.</li>
          )}
        </ul>
      </div>
    </div>
  )

  const renderRowsTab = () => {
    const project = projects.find((item) => item.id === selectedProjectId)
    return (
      <div className="space-y-6">
        <div className="bg-white rounded-lg shadow p-6 space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-xl font-semibold text-gray-900">Конфігурація ряду</h2>
              <p className="text-sm text-gray-500">
                Обраний проєкт: {project ? project.name : 'не обрано'}
              </p>
            </div>
            <select
              value={selectedProjectId}
              onChange={(event) => setSelectedProjectId(event.target.value)}
              className="rounded-md border border-gray-300 px-3 py-2 shadow-sm focus:border-primary-500 focus:outline-none"
            >
              <option value="">Оберіть проєкт</option>
              {projectOptions.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          </div>

          <form onSubmit={handleCreateRow} className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700">Назва ряду</label>
                <input
                  name="name"
                  value={rowForm.name}
                  onChange={handleRowFieldChange}
                  className="mt-1 w-full rounded-md border border-gray-300 px-3 py-2 shadow-sm focus:border-primary-500 focus:outline-none"
                  placeholder="Ряд №1"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">Тип</label>
                <select
                  name="kind"
                  value={rowForm.kind}
                  onChange={handleRowFieldChange}
                  className="mt-1 w-full rounded-md border border-gray-300 px-3 py-2 shadow-sm focus:border-primary-500 focus:outline-none"
                >
                  <option value="CI50">CI50</option>
                  <option value="PALLET">Pallet</option>
                  <option value="SHELF">Shelf</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">Глибина (мм)</label>
                <input
                  required
                  name="depth_mm"
                  value={rowForm.depth_mm}
                  onChange={handleRowFieldChange}
                  className="mt-1 w-full rounded-md border border-gray-300 px-3 py-2 shadow-sm focus:border-primary-500 focus:outline-none"
                  placeholder="600"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">Висота рами (мм)</label>
                <input
                  required
                  name="upright_height_mm"
                  value={rowForm.upright_height_mm}
                  onChange={handleRowFieldChange}
                  className="mt-1 w-full rounded-md border border-gray-300 px-3 py-2 shadow-sm focus:border-primary-500 focus:outline-none"
                  placeholder="3000"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">Кількість рядів</label>
                <input
                  name="row_quantity"
                  value={rowForm.row_quantity}
                  onChange={handleRowFieldChange}
                  className="mt-1 w-full rounded-md border border-gray-300 px-3 py-2 shadow-sm focus:border-primary-500 focus:outline-none"
                  placeholder="1"
                />
              </div>
            </div>

            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-semibold text-gray-900">Секції</h3>
                <button
                  type="button"
                  onClick={addSection}
                  className="inline-flex items-center rounded-md bg-gray-100 px-3 py-1 text-sm font-medium text-gray-700 hover:bg-gray-200"
                >
                  Додати секцію
                </button>
              </div>

              <div className="space-y-4">
                {rowForm.sections.map((section, index) => (
                  <div key={`section-${index}`} className="grid grid-cols-1 md:grid-cols-5 gap-3 border border-gray-200 rounded-lg p-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700">Довжина (мм)</label>
                      <input
                        required
                        value={section.length_mm}
                        onChange={(event) => handleSectionChange(index, 'length_mm', event.target.value)}
                        className="mt-1 w-full rounded-md border border-gray-300 px-3 py-2 shadow-sm focus:border-primary-500 focus:outline-none"
                        placeholder="1800"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700">Кількість секцій</label>
                      <input
                        required
                        value={section.qty}
                        onChange={(event) => handleSectionChange(index, 'qty', event.target.value)}
                        className="mt-1 w-full rounded-md border border-gray-300 px-3 py-2 shadow-sm focus:border-primary-500 focus:outline-none"
                        placeholder="2"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700">Рівнів</label>
                      <input
                        required
                        value={section.levels}
                        onChange={(event) => handleSectionChange(index, 'levels', event.target.value)}
                        className="mt-1 w-full rounded-md border border-gray-300 px-3 py-2 shadow-sm focus:border-primary-500 focus:outline-none"
                        placeholder="3"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700">Навантаження (кг)</label>
                      <input
                        required
                        value={section.shelf_load_kg}
                        onChange={(event) => handleSectionChange(index, 'shelf_load_kg', event.target.value)}
                        className="mt-1 w-full rounded-md border border-gray-300 px-3 py-2 shadow-sm focus:border-primary-500 focus:outline-none"
                        placeholder="400"
                      />
                    </div>
                    <div className="flex items-end">
                      <button
                        type="button"
                        onClick={() => removeSection(index)}
                        className="w-full rounded-md border border-red-200 px-3 py-2 text-sm font-medium text-red-600 hover:bg-red-50"
                        disabled={rowForm.sections.length === 1}
                      >
                        Видалити
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <button
              type="submit"
              className="inline-flex items-center justify-center rounded-md bg-primary-600 px-4 py-2 text-white shadow-sm hover:bg-primary-700"
            >
              Зберегти конфігурацію
            </button>
          </form>
        </div>

        <div className="bg-white rounded-lg shadow overflow-hidden">
          <div className="px-6 py-4 border-b border-gray-200 flex items-center justify-between">
            <h3 className="text-lg font-semibold text-gray-900">Ряди проєкту</h3>
            {rowsLoading && <span className="text-sm text-gray-500">Завантаження...</span>}
          </div>
          <ul className="divide-y divide-gray-100">
            {rowConfigs.map((row) => (
              <li key={row.id} className="px-6 py-4">
                <div className="flex items-start justify-between">
                  <div>
                    <p className="font-medium text-gray-900">{row.name || `Ряд ${row.id}`}</p>
                    <p className="text-sm text-gray-500">
                      Тип: {row.kind} • Глибина: {row.depth_mm} мм • Висота рами: {row.upright_height_mm} мм
                    </p>
                    <div className="mt-2 text-sm text-gray-500 space-y-1">
                      {Array.isArray(row.sections) &&
                        row.sections.map((section, index) => (
                          <p key={`${row.id}-section-${index}`}>
                            Секція {index + 1}: L={section.length_mm} мм, ×{section.qty} секцій, {section.levels} рівнів, навантаження {section.shelf_load_kg} кг
                          </p>
                        ))}
                    </div>
                  </div>
                  <button
                    type="button"
                    onClick={() => handleDeleteRow(row.id)}
                    className="rounded-md border border-red-200 px-3 py-2 text-sm font-medium text-red-600 hover:bg-red-50"
                  >
                    Видалити
                  </button>
                </div>
              </li>
            ))}
            {rowConfigs.length === 0 && !rowsLoading && (
              <li className="px-6 py-12 text-center text-gray-500">Конфігурацій ще немає.</li>
            )}
          </ul>
        </div>

        <div className="bg-white rounded-lg shadow p-6 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-semibold text-gray-900">Розрахунок проекту</h3>
            <button
              type="button"
              onClick={handleCalculate}
              disabled={calculationLoading || rowConfigs.length === 0}
              className="inline-flex items-center justify-center rounded-md bg-emerald-600 px-4 py-2 text-white shadow-sm hover:bg-emerald-700 disabled:bg-gray-300 disabled:text-gray-500"
            >
              {calculationLoading ? 'Розрахунок...' : 'Розпочати розрахунок проєкту'}
            </button>
          </div>

          <div className="space-y-3">
            {calculationResults.map((result) => (
              <div key={result.rowId} className="rounded-lg border border-emerald-200 bg-emerald-50 p-4">
                <h4 className="font-semibold text-emerald-800">{result.rowName}</h4>
                <pre className="mt-2 whitespace-pre-wrap text-sm text-emerald-900">{result.summary_text}</pre>
              </div>
            ))}
            {calculationResults.length === 0 && (
              <p className="text-sm text-gray-500">
                Натисніть «Розпочати розрахунок проєкту», щоб отримати специфікацію для кожного ряду.
              </p>
            )}
          </div>
        </div>
      </div>
    )
  }

  const renderContent = () => {
    // TEMPORARY: Allow bypassing auth if DISABLE_AUTH is set
    const disableAuth = import.meta.env.VITE_DISABLE_AUTH === 'true' || window.__disable_auth === true
    if (!authToken && !disableAuth) {
      return (
        <div className="rounded-lg border border-yellow-200 bg-yellow-50 p-6">
          <h2 className="text-lg font-semibold text-yellow-800">Немає токена автентифікації</h2>
          <p className="mt-2 text-sm text-yellow-700 mb-4">
            Введіть Firebase ID Token для автентифікації:
          </p>
          <form onSubmit={handleTokenSubmit} className="space-y-3">
            <input
              type="text"
              value={tokenInput}
              onChange={(e) => setTokenInput(e.target.value)}
              placeholder="Вставте Firebase ID Token тут..."
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            />
            <button
              type="submit"
              className="w-full px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              Увійти
            </button>
          </form>
          <p className="mt-4 text-xs text-yellow-600">
            Або передайте змінну <code>__initial_auth_token</code> до UI через window об'єкт.
          </p>
          <p className="mt-2 text-xs text-gray-500">
            Для розробки: встановіть <code>VITE_DISABLE_AUTH=true</code> або <code>window.__disable_auth = true</code>
          </p>
        </div>
      )
    }
    
    // If auth is disabled, use test user
    if (disableAuth && !authToken) {
      const testUserId = 'test-user-dev'
      if (!userId) {
        setUserId(testUserId)
      }
      // Set a dummy token for API calls (backend will ignore it if DISABLE_AUTH is set)
      const dummyToken = 'dev-token-bypass'
      if (!authToken) {
        setAuthToken(dummyToken)
        window.__initial_auth_token = dummyToken
      }
    }

    if (!appId || !userId) {
      return (
        <div className="rounded-lg border border-red-200 bg-red-50 p-6">
          <h2 className="text-lg font-semibold text-red-800">Недостатньо даних для ініціалізації</h2>
          <p className="mt-2 text-sm text-red-700">
            Перевірте, що змінні <code>__app_id</code> та <code>__initial_auth_token</code> доступні у вікні.
          </p>
        </div>
      )
    }

    if (authError) {
      return (
        <div className="rounded-lg border border-red-200 bg-red-50 p-6">
          <h2 className="text-lg font-semibold text-red-800">Проблема з Firebase</h2>
          <p className="mt-2 text-sm text-red-700">{authError}</p>
        </div>
      )
    }

    return (
      <>
        {activeTab === 'clients' && renderClientsTab()}
        {activeTab === 'projects' && renderProjectsTab()}
        {activeTab === 'rows' && renderRowsTab()}
      </>
    )
  }

  return (
    <div className="min-h-screen bg-gray-100">
      <header className="bg-white shadow">
        <div className="mx-auto max-w-6xl px-4 py-6 sm:px-6 lg:px-8">
          <div className="flex flex-col md:flex-row md:items-center md:justify-between">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">Rack System CRM</h1>
              <p className="text-sm text-gray-500">
                Користувач: {userId || 'невідомо'} • AppID: {appId}
              </p>
            </div>
            <div className="mt-4 md:mt-0 flex space-x-2 rounded-full bg-gray-100 p-1">
              {TABS.map((tab) => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`px-4 py-2 text-sm font-medium rounded-full transition ${
                    activeTab === tab.id ? 'bg-primary-600 text-white shadow' : 'text-gray-600 hover:bg-white'
                  }`}
                >
                  {tab.label}
                </button>
              ))}
            </div>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-4 py-8 sm:px-6 lg:px-8">
        {notification && (
          <div className="mb-6 rounded-lg border border-blue-200 bg-blue-50 px-4 py-3 text-sm text-blue-800">
            {notification}
          </div>
        )}
        {renderContent()}
      </main>
    </div>
  )
}

export default CrmDashboard

