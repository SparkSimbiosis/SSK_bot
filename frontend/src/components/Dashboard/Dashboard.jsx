import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { Edit2, Trash2, X } from 'lucide-react'
import useProjectStore from '../../store/useProjectStore'
import useClientStore from '../../store/useClientStore'

const STATUS_LABELS = {
  draft: 'Черновик',
  calculated: 'Рассчитан',
  drawing_generating: 'Генерация',
  completed: 'Завершен',
  error: 'Ошибка',
}

const Dashboard = () => {
  const projects = useProjectStore((state) => state.projects)
  const loading = useProjectStore((state) => state.loading)
  const error = useProjectStore((state) => state.error)
  const fetchProjects = useProjectStore((state) => state.fetchProjects)
  const deleteProject = useProjectStore((state) => state.deleteProject)

  const clients = useClientStore((state) => state.clients)
  const fetchClients = useClientStore((state) => state.fetchClients)
  const updateClient = useClientStore((state) => state.updateClient)
  const deleteClient = useClientStore((state) => state.deleteClient)
  const clientLoading = useClientStore((state) => state.loading)
  const clientError = useClientStore((state) => state.error)

  const [statusFilter, setStatusFilter] = useState('all')
  const [clientFilter, setClientFilter] = useState('all')
  const [search, setSearch] = useState('')
  const [editingClientId, setEditingClientId] = useState(null)
  const [editClientForm, setEditClientForm] = useState({
    name: '',
    contact_person: '',
    phone: '',
    email: '',
    comment: '',
  })

  useEffect(() => {
    fetchProjects()
    fetchClients().catch(() => {
      /* ignore errors, store handles */
    })
  }, [fetchProjects, fetchClients])

  const handleDelete = async (id, e) => {
    e.preventDefault()
    e.stopPropagation()
    if (window.confirm('Вы уверены, что хотите удалить этот проект?')) {
      await deleteProject(id)
    }
  }

  const handleEditClient = (client) => {
    setEditClientForm({
      name: client.name || '',
      contact_person: client.contact_person || '',
      phone: client.phone || '',
      email: client.email || '',
      comment: client.comment || '',
    })
    setEditingClientId(client.id)
  }

  const handleCancelEdit = () => {
    setEditingClientId(null)
    setEditClientForm({
      name: '',
      contact_person: '',
      phone: '',
      email: '',
      comment: '',
    })
  }

  const handleSaveClient = async (e) => {
    e.preventDefault()
    if (!editClientForm.name.trim()) {
      alert('Необходимо указать название клиента')
      return
    }
    try {
      await updateClient(editingClientId, editClientForm)
      setEditingClientId(null)
      setEditClientForm({
        name: '',
        contact_person: '',
        phone: '',
        email: '',
        comment: '',
      })
    } catch (err) {
      alert('Ошибка при сохранении клиента: ' + (err.message || 'Неизвестная ошибка'))
    }
  }

  const handleDeleteClient = async (clientId, e) => {
    e.preventDefault()
    e.stopPropagation()
    if (window.confirm('Вы уверены, что хотите удалить этого клиента?')) {
      try {
        await deleteClient(clientId)
      } catch (err) {
        alert('Ошибка при удалении клиента: ' + (err.message || 'Неизвестная ошибка'))
      }
    }
  }

  const filteredProjects = useMemo(() => {
    return projects.filter((project) => {
      const matchesStatus = statusFilter === 'all' || project.status === statusFilter
      const matchesClient = clientFilter === 'all' || project.client_id === Number(clientFilter)
      const matchesSearch =
        project.name.toLowerCase().includes(search.toLowerCase()) ||
        (project.client?.name || '').toLowerCase().includes(search.toLowerCase())
      return matchesStatus && matchesClient && matchesSearch
    })
  }, [projects, statusFilter, clientFilter, search])

  const getStatusBadge = (status) => {
    const statusColors = {
      draft: 'bg-gray-100 text-gray-800',
      calculated: 'bg-blue-100 text-blue-800',
      drawing_generating: 'bg-yellow-100 text-yellow-800',
      completed: 'bg-green-100 text-green-800',
      error: 'bg-red-100 text-red-800',
    }
    return (
      <span className={`px-2 py-1 text-xs font-semibold rounded-full ${statusColors[status] || statusColors.draft}`}>
        {STATUS_LABELS[status] || status}
      </span>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Проекты стеллажей</h1>
          <p className="text-sm text-gray-500">Управляйте проектами и отслеживайте статус расчетов и чертежей</p>
        </div>
        <div className="flex items-center space-x-3">
          <button
            onClick={fetchProjects}
            className="px-3 py-2 border border-gray-300 rounded-md text-sm text-gray-700 hover:bg-gray-100"
          >
            Обновить список
          </button>
          <Link
            to="/projects/new"
            className="bg-primary-600 hover:bg-primary-700 text-white font-medium py-2 px-4 rounded-md"
          >
            + Создать проект
          </Link>
        </div>
      </div>

      {/* Секция управления клиентами */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold text-gray-900">Клиенты</h2>
          <button
            onClick={fetchClients}
            className="px-3 py-2 border border-gray-300 rounded-md text-sm text-gray-700 hover:bg-gray-100"
          >
            Обновить
          </button>
        </div>
        {clientLoading && clients.length === 0 ? (
          <div className="flex justify-center items-center h-32">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
          </div>
        ) : clientError ? (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
            Ошибка: {clientError}
          </div>
        ) : clients.length === 0 ? (
          <p className="text-gray-500 text-center py-8">Клиентов пока нет. Создайте клиента при создании проекта.</p>
        ) : (
          <div className="space-y-3">
            {clients.map((client) => (
              <div
                key={client.id}
                className={`border rounded-lg p-4 ${editingClientId === client.id ? 'border-primary-500 bg-primary-50' : 'border-gray-200'}`}
              >
                {editingClientId === client.id ? (
                  <form onSubmit={handleSaveClient} className="space-y-3">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Название компании *</label>
                      <input
                        type="text"
                        value={editClientForm.name}
                        onChange={(e) => setEditClientForm({ ...editClientForm, name: e.target.value })}
                        className="w-full rounded-md border-gray-300 px-3 py-2"
                        required
                      />
                    </div>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">Контактное лицо</label>
                        <input
                          type="text"
                          value={editClientForm.contact_person}
                          onChange={(e) => setEditClientForm({ ...editClientForm, contact_person: e.target.value })}
                          className="w-full rounded-md border-gray-300 px-3 py-2"
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1">Телефон</label>
                        <input
                          type="tel"
                          value={editClientForm.phone}
                          onChange={(e) => setEditClientForm({ ...editClientForm, phone: e.target.value })}
                          className="w-full rounded-md border-gray-300 px-3 py-2"
                        />
                      </div>
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
                      <input
                        type="email"
                        value={editClientForm.email}
                        onChange={(e) => setEditClientForm({ ...editClientForm, email: e.target.value })}
                        className="w-full rounded-md border-gray-300 px-3 py-2"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">Комментарий</label>
                      <textarea
                        value={editClientForm.comment || ''}
                        onChange={(e) => setEditClientForm({ ...editClientForm, comment: e.target.value })}
                        rows={2}
                        className="w-full rounded-md border-gray-300 px-3 py-2"
                      />
                    </div>
                    <div className="flex justify-end space-x-2">
                      <button
                        type="button"
                        onClick={handleCancelEdit}
                        className="px-4 py-2 border border-gray-300 rounded-md text-sm text-gray-700 hover:bg-gray-100"
                      >
                        Отмена
                      </button>
                      <button
                        type="submit"
                        className="px-4 py-2 bg-primary-600 hover:bg-primary-700 text-white rounded-md text-sm"
                      >
                        Сохранить
                      </button>
                    </div>
                  </form>
                ) : (
                  <div className="flex justify-between items-start">
                    <div className="flex-1">
                      <h3 className="font-semibold text-gray-900">{client.name}</h3>
                      {client.contact_person && (
                        <p className="text-sm text-gray-600 mt-1">Контакт: {client.contact_person}</p>
                      )}
                      <div className="flex flex-wrap gap-3 mt-2 text-sm text-gray-500">
                        {client.phone && <span>📞 {client.phone}</span>}
                        {client.email && <span>✉️ {client.email}</span>}
                      </div>
                      {client.comment && (
                        <p className="text-sm text-gray-600 mt-2 italic">"{client.comment}"</p>
                      )}
                    </div>
                    <div className="flex items-center space-x-2 ml-4">
                      <button
                        onClick={() => handleEditClient(client)}
                        className="p-2 text-primary-600 hover:bg-primary-100 rounded-md"
                        title="Редактировать"
                      >
                        <Edit2 className="w-4 h-4" />
                      </button>
                      <button
                        onClick={(e) => handleDeleteClient(client.id, e)}
                        className="p-2 text-red-600 hover:bg-red-100 rounded-md"
                        title="Удалить"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="bg-white rounded-lg shadow-md p-4 flex flex-col md:flex-row md:items-end md:space-x-4 space-y-3 md:space-y-0">
        <div className="flex-1">
          <label className="block text-xs font-medium text-gray-500 uppercase tracking-wide">Поиск</label>
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Название проекта или клиента"
            className="mt-1 block w-full rounded-md border border-gray-300 px-3 py-2"
          />
        </div>
        <div>
          <label className="block text-xs font-medium text-gray-500 uppercase tracking-wide">Статус</label>
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="mt-1 block w-full rounded-md border border-gray-300 px-3 py-2"
          >
            <option value="all">Все</option>
            <option value="draft">Черновики</option>
            <option value="calculated">Рассчитанные</option>
            <option value="drawing_generating">Генерация</option>
            <option value="completed">Завершенные</option>
            <option value="error">С ошибками</option>
          </select>
        </div>
        <div>
          <label className="block text-xs font-medium text-gray-500 uppercase tracking-wide">Клиент</label>
          <select
            value={clientFilter}
            onChange={(e) => setClientFilter(e.target.value)}
            className="mt-1 block w-full rounded-md border border-gray-300 px-3 py-2"
          >
            <option value="all">Все</option>
            {clients.map((client) => (
              <option key={client.id} value={client.id}>
                {client.name}
              </option>
            ))}
          </select>
        </div>
      </div>

      {loading && projects.length === 0 ? (
        <div className="flex justify-center items-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
        </div>
      ) : error ? (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
          Ошибка: {error}
        </div>
      ) : filteredProjects.length === 0 ? (
        <div className="text-center py-12 bg-white rounded-lg shadow-md">
          <p className="text-gray-500 text-lg mb-4">Проектов по заданным условиям не найдено</p>
          <p className="text-sm text-gray-400">Измените фильтры или создайте новый проект</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {filteredProjects.map((project) => (
            <Link
              key={project.id}
              to={`/projects/${project.id}`}
              className="block bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow p-6"
            >
              <div className="flex justify-between items-start mb-4">
                <h3 className="text-xl font-semibold text-gray-900">{project.name}</h3>
                {getStatusBadge(project.status)}
              </div>
              <p className="text-sm text-gray-500 mb-2">
                Клиент: <span className="font-medium text-gray-700">{project.client?.name || '—'}</span>
              </p>
              <p className="text-sm text-gray-500 mb-1">
                Создан: {new Date(project.created_at).toLocaleDateString('ru-RU')}
              </p>
              {project.updated_at && (
                <p className="text-sm text-gray-500 mb-4">
                  Обновлен: {new Date(project.updated_at).toLocaleDateString('ru-RU')}
                </p>
              )}
              <div className="flex justify-between items-center">
                <Link
                  to={`/projects/${project.id}/results`}
                  onClick={(e) => e.stopPropagation()}
                  className="text-primary-600 hover:text-primary-700 text-sm"
                >
                  Результаты
                </Link>
                <div className="flex items-center space-x-3">
                  <Link
                    to={`/projects/${project.id}/drawing`}
                    onClick={(e) => e.stopPropagation()}
                    className="text-sm text-gray-600 hover:text-gray-800"
                  >
                    Чертежи
                  </Link>
                  <button
                    onClick={(e) => handleDelete(project.id, e)}
                    className="text-red-600 hover:text-red-800 text-sm"
                  >
                    Удалить
                  </button>
                </div>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  )
}

export default Dashboard

