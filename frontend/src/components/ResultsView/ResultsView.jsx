import { useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import useProjectStore from '../../store/useProjectStore'
import { filesAPI } from '../../services/api'
import { normalizeKind } from '../../utils/rowData'
import DrawingPanel from '../DrawingPanel/DrawingPanel'

const ResultsView = () => {
  const { id } = useParams()
  const projectId = Number(id)

  const currentProject = useProjectStore((state) => state.currentProject)
  const loading = useProjectStore((state) => state.loading)
  const error = useProjectStore((state) => state.error)
  const fetchProject = useProjectStore((state) => state.fetchProject)
  const generateAllDrawings = useProjectStore((state) => state.generateAllDrawings)

  useEffect(() => {
    if (projectId) {
      fetchProject(projectId)
    }
  }, [projectId, fetchProject])

  const handleGenerate = async () => {
    try {
      await generateAllDrawings(projectId)
      alert('Генерация файлов запущена. Обновите страницу позже.')
      fetchProject(projectId)
    } catch (err) {
      console.error('Ошибка генерации', err)
      alert('Ошибка при генерации файлов')
    }
  }

  const handleDownload = (type) => {
    const downloaders = {
      excel: filesAPI.downloadExcel,
      pdf: filesAPI.downloadPdf,
      dxf: filesAPI.downloadDxf,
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

  if (!currentProject?.calculation_result) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-500 text-lg mb-4">Расчет еще не выполнен</p>
        <div className="flex justify-center space-x-4">
          <Link
            to={`/projects/${id}`}
            className="inline-block bg-primary-600 hover:bg-primary-700 text-white font-medium py-2 px-4 rounded-md"
          >
            Вернуться к проекту
          </Link>
          <button
            onClick={handleGenerate}
            className="inline-block bg-indigo-600 hover:bg-indigo-700 text-white font-medium py-2 px-4 rounded-md"
          >
            Запустить генерацию файлов
          </button>
        </div>
      </div>
    )
  }

  const result = currentProject.calculation_result
  const totals = result.totals || {}
  const rows = result.rows || []

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Результаты расчета</h1>
          <p className="text-sm text-gray-500">Проект: {currentProject.name}</p>
        </div>
        <div className="flex space-x-4">
          <button
            onClick={handleGenerate}
            className="bg-indigo-600 hover:bg-indigo-700 text-white font-medium py-2 px-4 rounded-md"
          >
            Обновить файлы
          </button>
          <Link
            to={`/projects/${id}`}
            className="text-primary-600 hover:text-primary-700"
          >
            ← Вернуться к проекту
          </Link>
        </div>
      </div>

      <div className="bg-white rounded-lg shadow-md p-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Сводка</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div>
            <p className="text-sm text-gray-600">Рам</p>
            <p className="text-2xl font-bold text-gray-900">{totals.frames_qty ?? 0}</p>
          </div>
          <div>
            <p className="text-sm text-gray-600">Полок</p>
            <p className="text-2xl font-bold text-gray-900">{totals.shelves_qty ?? 0}</p>
          </div>
          <div>
            <p className="text-sm text-gray-600">Площадь (м²)</p>
            <p className="text-2xl font-bold text-gray-900">{totals.area_m2 ?? 0}</p>
          </div>
          <div>
            <p className="text-sm text-gray-600">Перемычки</p>
            <p className="text-2xl font-bold text-gray-900">
              {totals.crossbars?.total_qty || 0}
            </p>
          </div>
        </div>
      </div>

      {rows.length > 0 && (
        <div className="bg-white rounded-lg shadow-md p-6 space-y-4">
          <h2 className="text-xl font-semibold text-gray-900">Ряды проекта</h2>
          <div className="space-y-3">
            {rows.map((row) => (
              <div key={row.index} className="border border-gray-200 rounded-lg p-4 bg-gray-50">
                <div className="flex justify-between items-start">
                  <div>
                    <p className="text-sm font-semibold text-gray-900">
                      Ряд #{row.index} • {normalizeKind(row.kind) === 'PALLET' ? 'Паллетный' : 'Полочный'}
                    </p>
                    <p className="text-xs text-gray-500">
                      Количество: {row.row_quantity} • Глубина: {row.depth_mm} мм • Высота стойки: {row.upright_height} мм
                    </p>
                  </div>
                  <span className="text-xs text-gray-400">
                    Секций: {row.sections?.reduce((acc, s) => acc + (s.qty || 0), 0)}
                  </span>
                </div>
                <div className="mt-3 grid grid-cols-2 md:grid-cols-4 gap-4 text-xs text-gray-600">
                  <div className="bg-white border border-gray-200 rounded p-2">
                    <p className="text-[11px] uppercase tracking-wide text-gray-400">Рам (итого)</p>
                    <p className="text-base font-semibold text-gray-900">
                      {row.specification_total?.frames_qty ?? 0}
                    </p>
                  </div>
                  <div className="bg-white border border-gray-200 rounded p-2">
                    <p className="text-[11px] uppercase tracking-wide text-gray-400">Полок (итого)</p>
                    <p className="text-base font-semibold text-gray-900">
                      {row.specification_total?.shelves_qty ?? 0}
                    </p>
                  </div>
                  <div className="bg-white border border-gray-200 rounded p-2">
                    <p className="text-[11px] uppercase tracking-wide text-gray-400">Перемычки</p>
                    <p className="text-base font-semibold text-gray-900">
                      {row.specification_total?.crossbars?.total_qty ?? 0}
                    </p>
                  </div>
                  <div className="bg-white border border-gray-200 rounded p-2">
                    <p className="text-[11px] uppercase tracking-wide text-gray-400">Площадь</p>
                    <p className="text-base font-semibold text-gray-900">
                      {row.specification_total?.area_m2 ?? 0}
                    </p>
                  </div>
                </div>
                {row.summary && (
                  <p className="mt-3 text-xs text-gray-600 whitespace-pre-wrap bg-white border border-gray-200 rounded p-2">
                    {row.summary}
                  </p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {totals.traverses && totals.traverses.length > 0 && (
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">Траверсы</h2>
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Код</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Наименование</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Количество</th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {totals.traverses.map((traverse, index) => (
                  <tr key={index}>
                    <td className="px-4 py-3 text-sm text-gray-900">{traverse.code}</td>
                    <td className="px-4 py-3 text-sm text-gray-900">{traverse.name}</td>
                    <td className="px-4 py-3 text-sm text-gray-900">{traverse.qty}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {totals.boards && totals.boards.length > 0 && (
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">Полки (ДСП)</h2>
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Код</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Наименование</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Количество</th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {totals.boards.map((board, index) => (
                  <tr key={index}>
                    <td className="px-4 py-3 text-sm text-gray-900">{board.code}</td>
                    <td className="px-4 py-3 text-sm text-gray-900">{board.name}</td>
                    <td className="px-4 py-3 text-sm text-gray-900">{board.qty}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {totals.crossbars && (
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">Перемычки</h2>
          <div className="grid grid-cols-3 gap-4">
            <div>
              <p className="text-sm text-gray-600">Шаг (мм)</p>
              <p className="text-lg font-semibold text-gray-900">≤ {totals.crossbars.step_mm}</p>
            </div>
            <div>
              <p className="text-sm text-gray-600">Шт/полку</p>
              <p className="text-lg font-semibold text-gray-900">{totals.crossbars.qty_per_shelf}</p>
            </div>
            <div>
              <p className="text-sm text-gray-600">Всего</p>
              <p className="text-lg font-semibold text-gray-900">{totals.crossbars.total_qty}</p>
            </div>
          </div>
        </div>
      )}

      {totals.warnings && totals.warnings.length > 0 && (
        <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6">
          <h2 className="text-xl font-semibold text-yellow-900 mb-4">⚠️ Предупреждения</h2>
          <ul className="list-disc list-inside space-y-2">
            {totals.warnings.map((warning, index) => (
              <li key={index} className="text-yellow-800">{warning}</li>
            ))}
          </ul>
        </div>
      )}

      {rows.length > 0 && (
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">2D Візуалізація</h2>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {rows.map((row) => {
              const drawingData = {
                depth_mm: row.depth_mm,
                upright_height: row.upright_height || 5000,
                sections: row.sections || [],
                length_mm: row.sections?.reduce((sum, s) => sum + (s.length_mm || 0) * (s.qty || 1), 0) || 10000,
                width_mm: 5000,
                firespace: 100,
                operationcorridor: 2000,
                exparea: 0,
                cargo_height: row.sections?.[0]?.levels ? (row.sections[0].levels * 200) : 2000,
              }
              return (
                <div key={row.index} className="border border-gray-200 rounded-lg p-4">
                  <h3 className="text-sm font-semibold text-gray-700 mb-2">
                    Ряд #{row.index} • {normalizeKind(row.kind) === 'PALLET' ? 'Паллетный' : 'Полочный'}
                  </h3>
                  <DrawingPanel
                    rackData={drawingData}
                    rackKind={normalizeKind(row.kind)}
                  />
                </div>
              )
            })}
          </div>
        </div>
      )}

      <div className="bg-white rounded-lg shadow-md p-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Файлы</h2>
        <div className="flex flex-wrap gap-3">
          <button
            onClick={() => handleDownload('excel')}
            className="bg-green-600 hover:bg-green-700 text-white font-medium py-2 px-4 rounded-md"
          >
            📊 Скачать Excel
          </button>
          <button
            onClick={() => handleDownload('pdf')}
            className="bg-red-600 hover:bg-red-700 text-white font-medium py-2 px-4 rounded-md"
          >
            📄 Скачать PDF
          </button>
          <button
            onClick={() => handleDownload('dxf')}
            className="bg-blue-600 hover:bg-blue-700 text-white font-medium py-2 px-4 rounded-md"
          >
            📐 Скачать DXF
          </button>
          <button
            onClick={() => handleDownload('png')}
            className="bg-purple-600 hover:bg-purple-700 text-white font-medium py-2 px-4 rounded-md"
          >
            🖼️ Скачать PNG
          </button>
        </div>
      </div>
    </div>
  )
}

export default ResultsView

