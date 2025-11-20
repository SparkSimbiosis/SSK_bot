import { useState, useEffect, useMemo } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import {
  PlusCircle,
  Trash2,
  Loader2,
  Send,
  Download,
  Settings2,
  X,
  UserPlus,
} from 'lucide-react'
import useProjectStore from '../../store/useProjectStore'
import useClientStore from '../../store/useClientStore'
import {
  createInitialFormState,
  mapProjectToFormState,
  buildProjectPayload,
  calculateProjectTotals,
  DEFAULT_ROW,
  DEFAULT_SECTION,
  normalizeKind,
} from '../../utils/rowData'
import { filesAPI } from '../../services/api'
import DrawingPanel from '../DrawingPanel/DrawingPanel'

const KIND_OPTIONS = [
  { value: 'PALLET', label: 'Паллетный (фронтальный)' },
  { value: 'SHELF', label: 'Полочный (легкий)' },
]

const EMPTY_CLIENT_FORM = {
  name: '',
  contact_person: '',
  phone: '',
  email: '',
  comment: '',
}

const ProjectForm = () => {
  const { id } = useParams()
  const navigate = useNavigate()
  const projectId = id && id !== 'new' ? Number(id) : null

  const currentProject = useProjectStore((state) => state.currentProject)
  const projectLoading = useProjectStore((state) => state.loading)
  const projectError = useProjectStore((state) => state.error)
  const calculationResult = useProjectStore((state) => state.calculationResult)
  const fetchProject = useProjectStore((state) => state.fetchProject)
  const createProject = useProjectStore((state) => state.createProject)
  const updateProject = useProjectStore((state) => state.updateProject)
  const calculateProject = useProjectStore((state) => state.calculateProject)
  const generateAllDrawings = useProjectStore((state) => state.generateAllDrawings)
  const clearProjectError = useProjectStore((state) => state.clearError)
  const clearCurrentProject = useProjectStore((state) => state.clearCurrentProject)

  const clients = useClientStore((state) => state.clients)
  const fetchClients = useClientStore((state) => state.fetchClients)
  const createClient = useClientStore((state) => state.createClient)
  const clientLoading = useClientStore((state) => state.loading)
  const clientError = useClientStore((state) => state.error)

  const [formState, setFormState] = useState(createInitialFormState())
  const [activeRowIndex, setActiveRowIndex] = useState(0)
  const [localResult, setLocalResult] = useState(null)
  const [saving, setSaving] = useState(false)
  const [calculating, setCalculating] = useState(false)
  const [generating, setGenerating] = useState(false)
  const [isClientModalOpen, setIsClientModalOpen] = useState(false)
  const [clientForm, setClientForm] = useState(EMPTY_CLIENT_FORM)
  const [clientSaving, setClientSaving] = useState(false)

  useEffect(() => {
    fetchClients().catch(() => {
      /* errors handled via store */
    })
  }, [fetchClients])

  useEffect(() => {
    if (projectId) {
      fetchProject(projectId)
    } else {
      clearCurrentProject()
      setFormState(createInitialFormState())
      setLocalResult(null)
      setActiveRowIndex(0)
    }
  }, [projectId, fetchProject, clearCurrentProject])

  useEffect(() => {
    if (currentProject && projectId) {
      setFormState(mapProjectToFormState(currentProject))
      setActiveRowIndex(0)
    }
  }, [currentProject, projectId])

  useEffect(() => {
    if (calculationResult && projectId && calculationResult.project_id === projectId) {
      setLocalResult(calculationResult)
    }
  }, [calculationResult, projectId])

  useEffect(() => {
    setActiveRowIndex((prev) => {
      const maxIndex = Math.max(0, formState.rows.length - 1)
      return Math.min(prev, maxIndex)
    })
  }, [formState.rows.length])

  const totals = useMemo(() => calculateProjectTotals(formState.rows), [formState.rows])
  const activeRow = formState.rows[activeRowIndex] || { ...DEFAULT_ROW }
  const isPallet = normalizeKind(activeRow.kind) === 'PALLET'

  const resultData = localResult || calculationResult
  const specification = resultData?.specification
  const totalsSpec = specification?.totals
  const rowsSpec = specification?.rows ?? []

  const handleProjectFieldChange = (field, value) => {
    clearProjectError()
    setFormState((prev) => ({ ...prev, [field]: value }))
  }

  const handleRowFieldChange = (rowIndex, field, value) => {
    clearProjectError()
    setFormState((prev) => {
      const rows = prev.rows.map((row, idx) => {
        if (idx !== rowIndex) return row
        let nextValue = value
        if (['upright_height', 'depth_mm', 'row_quantity'].includes(field)) {
          nextValue = Number(value) || 0
        }
        if (field === 'kind') {
          nextValue = normalizeKind(value)
        }
        return {
          ...row,
          [field]: nextValue,
        }
      })
      return { ...prev, rows }
    })
  }

  const handleSectionChange = (rowIndex, sectionIndex, field, value) => {
    clearProjectError()
    setFormState((prev) => {
      const rows = prev.rows.map((row, idx) => {
        if (idx !== rowIndex) return row
        const sections = row.sections.map((section, sIdx) => {
          if (sIdx !== sectionIndex) return section
          const numericFields = ['length_mm', 'qty', 'levels', 'shelf_load_kg']
          const nextValue = numericFields.includes(field) ? Number(value) || 0 : value
          return { ...section, [field]: nextValue }
        })
        return { ...row, sections }
      })
      return { ...prev, rows }
    })
  }

  const addRow = () => {
    clearProjectError()
    setFormState((prev) => {
      const rows = [...prev.rows, { ...DEFAULT_ROW }]
      setActiveRowIndex(rows.length - 1)
      return { ...prev, rows }
    })
  }

  const removeRow = (rowIndex) => {
    if (formState.rows.length === 1) {
      return
    }
    clearProjectError()
    setFormState((prev) => ({
      ...prev,
      rows: prev.rows.filter((_, idx) => idx !== rowIndex),
    }))
    setActiveRowIndex((prev) => (rowIndex === prev ? Math.max(0, prev - 1) : prev))
  }

  const addSection = (rowIndex) => {
    clearProjectError()
    setFormState((prev) => {
      const rows = prev.rows.map((row, idx) => {
        if (idx !== rowIndex) return row
        return {
          ...row,
          sections: [...row.sections, { ...DEFAULT_SECTION }],
        }
      })
      return { ...prev, rows }
    })
  }

  const removeSection = (rowIndex, sectionIndex) => {
    clearProjectError()
    setFormState((prev) => {
      const rows = prev.rows.map((row, idx) => {
        if (idx !== rowIndex) return row
        if (row.sections.length === 1) return row
        return {
          ...row,
          sections: row.sections.filter((_, sIdx) => sIdx !== sectionIndex),
        }
      })
      return { ...prev, rows }
    })
  }

  const saveProject = async () => {
    const payload = buildProjectPayload(formState)
    if (!payload.name || !payload.name.trim()) {
      throw new Error('Необходимо указать название проекта')
    }
    if (!payload.client_id) {
      throw new Error('Не выбран клиент')
    }
    setSaving(true)
    try {
      const project = projectId
        ? await updateProject(projectId, payload)
        : await createProject(payload)
      if (!projectId && project?.id) {
        navigate(`/projects/${project.id}`, { replace: true })
      }
      return project
    } catch (err) {
      // Ошибка уже обрабатывается в store
      throw err
    } finally {
      setSaving(false)
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    try {
      await saveProject()
    } catch (err) {
      const errorMessage = err.response?.data?.detail || err.message || 'Ошибка при сохранении проекта'
      alert(errorMessage)
      console.error('Ошибка при сохранении проекта:', err)
    }
  }

  const handleCalculate = async () => {
    clearProjectError()
    setLocalResult(null)
    
    // Проверка на наличие названия проекта перед расчетом
    if (!formState.name || !formState.name.trim()) {
      const errorMsg = 'Необходимо указать название проекта перед расчетом'
      alert(errorMsg)
      return
    }
    
    setCalculating(true)
    try {
      const project = projectId ? currentProject || (await fetchProject(projectId)) : await saveProject()
      if (!project?.id) {
        throw new Error('Проект не найден')
      }
      const result = await calculateProject(project.id)
      setLocalResult(result)
    } catch (err) {
      const errorMessage = err.response?.data?.detail || err.message || 'Ошибка при расчете проекта'
      alert(errorMessage)
      console.error('Ошибка при расчете проекта:', err)
    } finally {
      setCalculating(false)
    }
  }

  const handleGenerateDrawings = async () => {
    if (!projectId && !currentProject?.id) {
      alert('Сохраните проект перед генерацией чертежей')
      return
    }
    clearProjectError()
    setGenerating(true)
    try {
      const project = projectId ? currentProject || (await fetchProject(projectId)) : await saveProject()
      await generateAllDrawings(project.id)
      alert('Генерация чертежей запущена. Проверьте статус позже.')
    } catch (err) {
      console.error('Ошибка генерации чертежей', err)
    } finally {
      setGenerating(false)
    }
  }

  const handleDownload = (type) => {
    if (!projectId && !currentProject?.id) {
      alert('Сначала сохраните и рассчитайте проект')
      return
    }
    const targetId = projectId || currentProject?.id
    const downloaders = {
      excel: filesAPI.downloadExcel,
      pdf: filesAPI.downloadPdf,
      dxf: filesAPI.downloadDxf,
      png: filesAPI.downloadPng,
    }
    downloaders[type](targetId)
  }

  const handleOpenClientModal = () => {
    setClientForm(EMPTY_CLIENT_FORM)
    setIsClientModalOpen(true)
  }

  const handleClientFormChange = (field, value) => {
    setClientForm((prev) => ({ ...prev, [field]: value }))
  }

  const handleCreateClient = async (e) => {
    e.preventDefault()
    if (!clientForm.name.trim()) {
      return
    }
    setClientSaving(true)
    try {
      const newClient = await createClient(clientForm)
      setFormState((prev) => ({ ...prev, client_id: newClient.id }))
      setIsClientModalOpen(false)
    } catch (err) {
      console.error('Ошибка при создании клиента', err)
    } finally {
      setClientSaving(false)
    }
  }

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">
            {projectId ? `Проект #${projectId}` : 'Новый проект RackStack'}
          </h1>
          <p className="text-sm text-gray-500">
            Управляйте клиентами, собирайте стеллажные ряды и запускайте расчёт спецификации
          </p>
        </div>
        {projectId && (
          <button
            onClick={() => navigate(`/projects/${projectId}/results`)}
            className="hidden md:flex items-center px-4 py-2 rounded-md text-sm font-medium text-primary-700 bg-primary-100 hover:bg-primary-200"
          >
            <Settings2 className="w-4 h-4 mr-2" /> Детальная информация
          </button>
        )}
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-8">
        <div className="xl:col-span-1 space-y-6">
          <form onSubmit={handleSubmit} className="bg-white p-6 rounded-xl shadow-lg space-y-6">
            <div>
              <label className="block text-sm font-medium text-gray-700">Название проекта</label>
              <input
                type="text"
                value={formState.name}
                onChange={(e) => handleProjectFieldChange('name', e.target.value)}
                placeholder="Склад №1"
                className="mt-1 block w-full rounded-lg border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 p-2"
                required
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700">Клиент</label>
              <div className="mt-1 flex space-x-2">
              <select
                  value={formState.client_id ?? ''}
                  onChange={(e) => handleProjectFieldChange('client_id', e.target.value ? Number(e.target.value) : null)}
                  className="block w-full rounded-lg border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 p-2"
                  required
                >
                  <option value="">Выберите клиента</option>
                  {clients.map((client) => (
                    <option key={client.id} value={client.id}>
                      {client.name}
                  </option>
                ))}
              </select>
                <button
                  type="button"
                  onClick={handleOpenClientModal}
                  className="p-2 rounded-lg border border-gray-300 text-gray-600 hover:text-primary-600 hover:border-primary-400 transition"
                  title="Создать нового клиента"
                >
                  <UserPlus className="w-5 h-5" />
                </button>
            </div>
              {(clientLoading || clientSaving) && (
                <p className="text-xs text-gray-400 mt-1 flex items-center">
                  <Loader2 className="w-3 h-3 mr-1 animate-spin" /> Обновляем список клиентов...
                </p>
              )}
              {clientError && (
                <p className="text-xs text-red-500 mt-1">
                  Ошибка загрузки клиентов: {clientError}
                </p>
              )}
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700">Комментарий</label>
              <textarea
                value={formState.comment || ''}
                onChange={(e) => handleProjectFieldChange('comment', e.target.value)}
                placeholder="Дополнительная информация о проекте..."
                rows={3}
                className="mt-1 block w-full rounded-lg border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 p-2"
              />
            </div>

            <div className="rounded-lg bg-primary-50 border border-primary-100 p-4 text-sm text-primary-800 space-y-1">
              <p>
                Всего рядов: <strong>{totals.totalRows}</strong>
              </p>
              <p>
                Всего секций: <strong>{totals.totalSections}</strong>
              </p>
              <p>
                Всего уровней хранения: <strong>{totals.totalLevels}</strong>
              </p>
            </div>

            {(projectError) && (
              <div className="p-4 bg-red-50 border border-red-200 text-red-700 rounded-lg text-sm">
                {projectError}
              </div>
            )}

            <button
              type="submit"
              disabled={saving || projectLoading}
              className={`w-full flex items-center justify-center px-4 py-3 rounded-lg text-white text-lg font-medium transition ${
                saving || projectLoading ? 'bg-primary-300 cursor-not-allowed' : 'bg-primary-600 hover:bg-primary-700'
              }`}
            >
              {saving || projectLoading ? (
                <>
                  <Loader2 className="w-5 h-5 mr-2 animate-spin" /> Сохраняем...
                </>
              ) : (
                <>
                  <Send className="w-5 h-5 mr-2" /> Сохранить проект
                </>
              )}
            </button>
          </form>

          <div className="bg-white p-6 rounded-xl shadow-lg space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-semibold text-gray-900">Ряды проекта</h2>
              <button
                type="button"
                onClick={addRow}
                className="flex items-center px-3 py-2 rounded-md text-sm font-medium text-primary-700 bg-primary-100 hover:bg-primary-200"
              >
                <PlusCircle className="w-4 h-4 mr-2" /> Добавить ряд
              </button>
            </div>
            <div className="space-y-2">
              {formState.rows.map((row, index) => {
                const isActive = index === activeRowIndex
                return (
                  <div
                    key={index}
                    className={`border rounded-lg p-3 cursor-pointer transition ${
                      isActive ? 'border-primary-500 bg-primary-50' : 'border-gray-200 bg-white hover:border-primary-300'
                    }`}
                    onClick={() => setActiveRowIndex(index)}
                  >
                    <div className="flex justify-between items-start">
                      <div>
                        <p className="text-sm font-semibold text-gray-900">Ряд #{index + 1}</p>
                        <p className="text-xs text-gray-500">
                          Тип: {normalizeKind(row.kind) === 'PALLET' ? 'Паллетный' : 'Полочный'} • Кол-во рядов: {row.row_quantity}
                        </p>
                        <p className="text-xs text-gray-500">
                          Глубина: {row.depth_mm} мм • Высота стойки: {row.upright_height} мм
                        </p>
                      </div>
                      {formState.rows.length > 1 && (
                        <button
                          type="button"
                          onClick={(e) => {
                            e.stopPropagation()
                            removeRow(index)
                          }}
                          className="text-red-500 hover:text-red-700 p-1 rounded-full hover:bg-red-100"
                          title="Удалить ряд"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      )}
                    </div>
                  </div>
                )
              })}
            </div>
          </div>
        </div>

        <div className="xl:col-span-2 space-y-6">
          <div className="bg-white p-6 rounded-xl shadow-lg space-y-6">
            <div className="flex justify-between items-center">
              <h2 className="text-xl font-semibold text-gray-900">Конфигурация ряда #{activeRowIndex + 1}</h2>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700">Тип стеллажа</label>
                <select
                  value={normalizeKind(activeRow.kind)}
                  onChange={(e) => handleRowFieldChange(activeRowIndex, 'kind', e.target.value)}
                  className="mt-1 block w-full rounded-lg border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 p-2"
                >
                  {KIND_OPTIONS.map((option) => (
                    <option key={option.value} value={option.value}>
                      {option.label}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">Высота стойки (мм)</label>
                <input
                  type="number"
                  min={2000}
                  value={activeRow.upright_height}
                  onChange={(e) => handleRowFieldChange(activeRowIndex, 'upright_height', e.target.value)}
                  className="mt-1 block w-full rounded-lg border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 p-2"
                  required
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">Глубина ряда (мм)</label>
                <input
                  type="number"
                  min={500}
                  value={activeRow.depth_mm}
                  onChange={(e) => handleRowFieldChange(activeRowIndex, 'depth_mm', e.target.value)}
                  className="mt-1 block w-full rounded-lg border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 p-2"
                  required
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">Количество одинаковых рядов</label>
                <input
                  type="number"
                  min={1}
                  value={activeRow.row_quantity}
                  onChange={(e) => handleRowFieldChange(activeRowIndex, 'row_quantity', e.target.value)}
                  className="mt-1 block w-full rounded-lg border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 p-2"
                  required
                />
              </div>
            </div>

            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-semibold text-gray-900">Секции ряда</h3>
              <button
                type="button"
                  onClick={() => addSection(activeRowIndex)}
                className="flex items-center px-3 py-2 rounded-md text-sm font-medium text-primary-700 bg-primary-100 hover:bg-primary-200"
              >
                <PlusCircle className="w-4 h-4 mr-2" /> Добавить секцию
              </button>
            </div>
            <div className="space-y-4">
                {activeRow.sections.map((section, sectionIndex) => (
                  <div key={sectionIndex} className="p-4 border border-gray-200 rounded-lg bg-gray-50 space-y-4">
                    <div className="flex justify-between items-center">
                      <p className="font-medium text-gray-700">Секция #{sectionIndex + 1}</p>
                      {activeRow.sections.length > 1 && (
                      <button
                        type="button"
                          onClick={() => removeSection(activeRowIndex, sectionIndex)}
                        className="text-red-500 hover:text-red-700 p-1 rounded-full hover:bg-red-100"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    )}
                  </div>
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                    <div>
                      <label className="block text-xs font-medium text-gray-600">Длина (мм)</label>
                      <input
                        type="number"
                        min={1000}
                        value={section.length_mm}
                          onChange={(e) => handleSectionChange(activeRowIndex, sectionIndex, 'length_mm', e.target.value)}
                        className="mt-1 block w-full rounded-md border-gray-300 shadow-sm p-2"
                        required
                      />
                    </div>
                    <div>
                      <label className="block text-xs font-medium text-gray-600">Количество (шт)</label>
                      <input
                        type="number"
                        min={1}
                        value={section.qty}
                          onChange={(e) => handleSectionChange(activeRowIndex, sectionIndex, 'qty', e.target.value)}
                        className="mt-1 block w-full rounded-md border-gray-300 shadow-sm p-2"
                        required
                      />
                    </div>
                    <div>
                      <label className="block text-xs font-medium text-gray-600">Уровни</label>
                      <input
                        type="number"
                        min={1}
                        value={section.levels}
                          onChange={(e) => handleSectionChange(activeRowIndex, sectionIndex, 'levels', e.target.value)}
                        className="mt-1 block w-full rounded-md border-gray-300 shadow-sm p-2"
                        required
                      />
                    </div>
                    <div>
                      <label className="block text-xs font-medium text-gray-600">
                        {isPallet ? 'Нагрузка на паллету (кг)' : 'Нагрузка на полку (кг)'}
                      </label>
                      <input
                        type="number"
                        min={isPallet ? 100 : 50}
                          value={section.shelf_load_kg}
                          onChange={(e) => handleSectionChange(activeRowIndex, sectionIndex, 'shelf_load_kg', e.target.value)}
                        className="mt-1 block w-full rounded-md border-gray-300 shadow-sm p-2"
                        required
                      />
                    </div>
                  </div>
                </div>
              ))}
              </div>
            </div>
          </div>

          <div className="bg-white p-6 rounded-xl shadow-lg space-y-4">
            <div className="flex flex-wrap items-center gap-3">
              <button
                onClick={handleCalculate}
                disabled={calculating || projectLoading}
                className={`flex items-center px-4 py-2 rounded-lg text-white font-medium transition ${
                  calculating || projectLoading ? 'bg-green-300 cursor-not-allowed' : 'bg-green-600 hover:bg-green-700'
                }`}
              >
                {calculating || projectLoading ? (
                  <>
                    <Loader2 className="w-4 h-4 mr-2 animate-spin" /> Рассчитываем...
                  </>
                ) : (
                  <>
                    <Send className="w-4 h-4 mr-2" /> Рассчитать спецификацию
                  </>
                )}
              </button>
              <button
                onClick={handleGenerateDrawings}
                disabled={generating || projectLoading}
                className={`flex items-center px-4 py-2 rounded-lg text-white font-medium transition ${
                  generating || projectLoading ? 'bg-indigo-300 cursor-not-allowed' : 'bg-indigo-600 hover:bg-indigo-700'
                }`}
              >
                {generating ? (
                  <>
                    <Loader2 className="w-4 h-4 mr-2 animate-spin" /> Генерация...
                  </>
                ) : (
                  <>
                    <Download className="w-4 h-4 mr-2" /> Генерировать чертежи
                  </>
                )}
              </button>
            </div>

            {resultData ? (
              <div className="bg-gray-50 border border-gray-200 rounded-lg p-5 space-y-5">
                <div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">Сводка по проекту</h3>
                  <p className="whitespace-pre-wrap text-sm text-gray-700">
                    {resultData.summary || 'Сводная информация обновляется...'}
                  </p>
                </div>

                {totalsSpec && (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 text-sm">
                  <div className="bg-white border border-gray-200 rounded-lg p-3">
                    <p className="text-gray-500">Рам</p>
                      <p className="text-xl font-semibold text-gray-900">{totalsSpec.frames_qty ?? '—'}</p>
                  </div>
                  <div className="bg-white border border-gray-200 rounded-lg p-3">
                    <p className="text-gray-500">Полок / уровней</p>
                      <p className="text-xl font-semibold text-gray-900">{totalsSpec.shelves_qty ?? '—'}</p>
                  </div>
                  <div className="bg-white border border-gray-200 rounded-lg p-3">
                    <p className="text-gray-500">Перемычки</p>
                      <p className="text-xl font-semibold text-gray-900">{totalsSpec.crossbars?.total_qty ?? 0}</p>
                  </div>
                  <div className="bg-white border border-gray-200 rounded-lg p-3">
                    <p className="text-gray-500">Площадь хранения (м²)</p>
                      <p className="text-xl font-semibold text-gray-900">{totalsSpec.area_m2 ?? '—'}</p>
                    </div>
                  </div>
                )}

                {rowsSpec.length > 0 && (
                  <div className="space-y-3">
                    <h4 className="text-sm font-semibold text-gray-700 uppercase tracking-wide">Ряды проекта</h4>
                    <div className="space-y-2">
                      {rowsSpec.map((row) => (
                        <div key={row.index} className="border border-gray-200 rounded-lg bg-white p-4">
                          <div className="flex justify-between items-start">
                            <div>
                              <p className="text-sm font-semibold text-gray-900">
                                Ряд #{row.index} • {normalizeKind(row.kind) === 'PALLET' ? 'Паллетный' : 'Полочный'}
                              </p>
                              <p className="text-xs text-gray-500">
                                Количество: {row.row_quantity} • Глубина: {row.depth_mm} мм • Высота: {row.upright_height} мм
                              </p>
                            </div>
                            <span className="text-xs text-gray-400">
                              Секций: {row.sections?.reduce((acc, s) => acc + (s.qty || 0), 0)}
                            </span>
                          </div>
                          <div className="mt-2 text-xs text-gray-600 space-y-1">
                            <p>Резюме:</p>
                            <p className="bg-gray-50 border border-gray-200 rounded p-2 whitespace-pre-wrap">
                              {row.summary}
                            </p>
                          </div>
                          <div className="mt-4">
                            <DrawingPanel
                              rackData={{
                                depth_mm: row.depth_mm,
                                upright_height: row.upright_height || 5000,
                                sections: row.sections || [],
                                length_mm: row.sections?.reduce((sum, s) => sum + (s.length_mm || 0) * (s.qty || 1), 0) || 10000,
                                width_mm: 5000,
                                firespace: 100,
                                operationcorridor: 2000,
                                exparea: 0,
                                cargo_height: row.sections?.[0]?.levels ? (row.sections[0].levels * 200) : 2000,
                              }}
                              rackKind={normalizeKind(row.kind)}
                            />
                          </div>
                        </div>
                      ))}
                  </div>
                </div>
                )}

                <div className="flex flex-wrap gap-3">
                  <button
                    onClick={() => handleDownload('excel')}
                    className="flex items-center px-3 py-2 rounded-md bg-green-500 hover:bg-green-600 text-white text-sm"
                  >
                    <Download className="w-4 h-4 mr-2" /> XLSX Спецификация
                  </button>
                  <button
                    onClick={() => handleDownload('pdf')}
                    className="flex items-center px-3 py-2 rounded-md bg-red-500 hover:bg-red-600 text-white text-sm"
                  >
                    <Download className="w-4 h-4 mr-2" /> PDF Чертеж
                  </button>
                  <button
                    onClick={() => handleDownload('dxf')}
                    className="flex items-center px-3 py-2 rounded-md bg-blue-500 hover:bg-blue-600 text-white text-sm"
                  >
                    <Download className="w-4 h-4 mr-2" /> DXF Чертеж
                  </button>
                  <button
                    onClick={() => handleDownload('png')}
                    className="flex items-center px-3 py-2 rounded-md bg-purple-500 hover:bg-purple-600 text-white text-sm"
                  >
                    <Download className="w-4 h-4 mr-2" /> PNG Схема
                  </button>
                </div>
              </div>
            ) : (
              <div className="bg-white border border-dashed border-gray-300 rounded-lg p-6 text-center text-gray-500">
                <Send className="w-6 h-6 mx-auto mb-2 text-primary-400" />
                Укажите параметры и запустите расчет, чтобы увидеть спецификацию и файлы.
              </div>
            )}
          </div>
        </div>
      </div>

      {isClientModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
          <div className="bg-white rounded-lg shadow-2xl w-full max-w-lg">
            <div className="flex items-center justify-between border-b border-gray-200 px-6 py-4">
              <h3 className="text-lg font-semibold text-gray-900">Новый клиент</h3>
              <button
                type="button"
                onClick={() => setIsClientModalOpen(false)}
                className="text-gray-500 hover:text-gray-700"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            <form onSubmit={handleCreateClient} className="px-6 py-4 space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700">Название компании *</label>
                <input
                  type="text"
                  value={clientForm.name}
                  onChange={(e) => handleClientFormChange('name', e.target.value)}
                  className="mt-1 block w-full rounded-lg border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 p-2"
                  required
                />
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700">Контактное лицо</label>
                  <input
                    type="text"
                    value={clientForm.contact_person}
                    onChange={(e) => handleClientFormChange('contact_person', e.target.value)}
                    className="mt-1 block w-full rounded-lg border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 p-2"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700">Телефон</label>
                  <input
                    type="tel"
                    value={clientForm.phone}
                    onChange={(e) => handleClientFormChange('phone', e.target.value)}
                    className="mt-1 block w-full rounded-lg border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 p-2"
                  />
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">Email</label>
                <input
                  type="email"
                  value={clientForm.email}
                  onChange={(e) => handleClientFormChange('email', e.target.value)}
                  className="mt-1 block w-full rounded-lg border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 p-2"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">Комментарий</label>
                <textarea
                  value={clientForm.comment || ''}
                  onChange={(e) => handleClientFormChange('comment', e.target.value)}
                  placeholder="Дополнительная информация о клиенте..."
                  rows={3}
                  className="mt-1 block w-full rounded-lg border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 p-2"
                />
              </div>
              {clientError && (
                <div className="p-3 bg-red-50 border border-red-200 text-red-700 rounded-lg text-sm">
                  {clientError}
                </div>
              )}
              <div className="flex justify-end space-x-3 pt-2">
                <button
                  type="button"
                  onClick={() => setIsClientModalOpen(false)}
                  className="px-4 py-2 rounded-md border border-gray-300 text-gray-600 hover:bg-gray-100"
                >
                  Отмена
                </button>
                <button
                  type="submit"
                  disabled={clientSaving}
                  className={`px-4 py-2 rounded-md text-white ${
                    clientSaving ? 'bg-primary-300 cursor-not-allowed' : 'bg-primary-600 hover:bg-primary-700'
                  }`}
                >
                  {clientSaving ? (
                    <span className="flex items-center">
                      <Loader2 className="w-4 h-4 mr-2 animate-spin" /> Создаем...
                    </span>
                  ) : (
                    'Создать'
                  )}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}

export default ProjectForm

