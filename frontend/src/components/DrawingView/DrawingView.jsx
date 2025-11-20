import { useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import useProjectStore from '../../store/useProjectStore'
import { drawingsAPI, filesAPI } from '../../services/api'

const DrawingView = () => {
  const { id } = useParams()
  const projectId = Number(id)
  const currentProject = useProjectStore((state) => state.currentProject)
  const loading = useProjectStore((state) => state.loading)
  const error = useProjectStore((state) => state.error)
  const fetchProject = useProjectStore((state) => state.fetchProject)

  useEffect(() => {
    if (projectId) {
      fetchProject(projectId)
    }
  }, [projectId, fetchProject])

  const triggerGeneration = async (format) => {
    try {
      const mapping = {
        dxf: drawingsAPI.generateDxf,
        pdf: drawingsAPI.generatePdf,
        png: drawingsAPI.generatePng,
        all: drawingsAPI.generateAll,
      }
      await mapping[format](projectId)
      alert('Генерация запущена. Обновите страницу позже.')
      fetchProject(projectId)
    } catch (err) {
      console.error('Ошибка при генерации', err)
      alert('Ошибка при генерации: ' + (err.response?.data?.detail || err.message))
    }
  }

  const handleDownload = (type) => {
    const downloaders = {
      dxf: filesAPI.downloadDxf,
      pdf: filesAPI.downloadPdf,
      png: filesAPI.downloadPng,
    }
    downloaders[type](projectId)
  }

  if (loading && !currentProject) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
        Ошибка: {error}
      </div>
    )
  }

  return (
    <div className="max-w-6xl mx-auto">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold text-gray-900">Чертежи проекта</h1>
        <Link
          to={`/projects/${id}`}
          className="text-primary-600 hover:text-primary-700"
        >
          ← Вернуться к проекту
        </Link>
      </div>

      <div className="bg-white rounded-lg shadow-md p-6 space-y-4">
        <h2 className="text-xl font-semibold text-gray-900">Генерация файлов</h2>
        <p className="text-sm text-gray-600">
          Запустите генерацию для нужного формата. После завершения вы сможете скачать файлы ниже.
        </p>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="border border-gray-200 rounded-lg p-4 flex items-center justify-between">
            <div>
              <p className="font-medium text-gray-900">DXF чертеж</p>
              <p className="text-sm text-gray-500">2D чертеж для CAD</p>
            </div>
            <div className="flex items-center space-x-3">
              {currentProject?.dxf_url ? (
                <button
                  onClick={() => handleDownload('dxf')}
                  className="bg-blue-600 hover:bg-blue-700 text-white font-medium py-2 px-4 rounded-md"
                >
                  Скачать DXF
                </button>
              ) : (
                <button
                  onClick={() => triggerGeneration('dxf')}
                  className="bg-primary-600 hover:bg-primary-700 text-white font-medium py-2 px-4 rounded-md"
                >
                  Генерировать DXF
                </button>
              )}
            </div>
          </div>

          <div className="border border-gray-200 rounded-lg p-4 flex items-center justify-between">
            <div>
              <p className="font-medium text-gray-900">PDF чертеж</p>
              <p className="text-sm text-gray-500">Коммерческое предложение / визуализация</p>
            </div>
            <div className="flex items-center space-x-3">
              {currentProject?.pdf_url ? (
                <button
                  onClick={() => handleDownload('pdf')}
                  className="bg-red-600 hover:bg-red-700 text-white font-medium py-2 px-4 rounded-md"
                >
                  Скачать PDF
                </button>
              ) : (
                <button
                  onClick={() => triggerGeneration('pdf')}
                  className="bg-primary-600 hover:bg-primary-700 text-white font-medium py-2 px-4 rounded-md"
                >
                  Генерировать PDF
                </button>
              )}
            </div>
          </div>

          <div className="border border-gray-200 rounded-lg p-4 flex items-center justify-between">
            <div>
              <p className="font-medium text-gray-900">PNG схема</p>
              <p className="text-sm text-gray-500">Быстрый предпросмотр</p>
            </div>
            <div className="flex items-center space-x-3">
              {currentProject?.png_url ? (
                <button
                  onClick={() => handleDownload('png')}
                  className="bg-purple-600 hover:bg-purple-700 text-white font-medium py-2 px-4 rounded-md"
                >
                  Скачать PNG
                </button>
              ) : (
                <button
                  onClick={() => triggerGeneration('png')}
                  className="bg-primary-600 hover:bg-primary-700 text-white font-medium py-2 px-4 rounded-md"
                >
                  Генерировать PNG
                </button>
              )}
            </div>
          </div>
        </div>

        <div className="border border-dashed border-gray-300 rounded-lg p-4">
          <button
            onClick={() => triggerGeneration('all')}
            className="bg-indigo-600 hover:bg-indigo-700 text-white font-medium py-2 px-4 rounded-md"
          >
            Сгенерировать все форматы
          </button>
          <p className="text-xs text-gray-500 mt-2">
            Эта операция запустит генерацию DXF, PDF и PNG одновременно через Celery.
          </p>
        </div>
      </div>
    </div>
  )
}

export default DrawingView

