export const DEFAULT_SECTION = {
  length_mm: 2700,
  qty: 1,
  levels: 3,
  shelf_load_kg: 800,
}

export const DEFAULT_ROW = {
  kind: 'PALLET',
  upright_height: 9000,
  depth_mm: 1100,
  row_quantity: 1,
  sections: [{ ...DEFAULT_SECTION }],
}

export const createInitialFormState = () => ({
  name: '',
  client_id: null,
  comment: '',
  rows: [{ ...DEFAULT_ROW }],
})

export const normalizeKind = (kind) => {
  if (!kind) return 'PALLET'
  const upper = String(kind).toUpperCase()
  if (['PALLET', 'SHELF', 'CИ50'].includes(upper)) {
    return upper === 'CИ50' ? 'PALLET' : upper
  }
  return 'PALLET'
}

export const mapRowToState = (row) => {
  if (!row) {
    return { ...DEFAULT_ROW }
  }
  return {
    kind: normalizeKind(row.kind),
    upright_height: Number(row.upright_height) || DEFAULT_ROW.upright_height,
    depth_mm: Number(row.depth_mm) || DEFAULT_ROW.depth_mm,
    row_quantity: Number(row.row_quantity) || 1,
    sections: Array.isArray(row.sections) && row.sections.length > 0
      ? row.sections.map((section) => ({
          length_mm: Number(section.length_mm) || DEFAULT_SECTION.length_mm,
          qty: Number(section.qty) || DEFAULT_SECTION.qty,
          levels: Number(section.levels) || DEFAULT_SECTION.levels,
          shelf_load_kg: Number(section.shelf_load_kg ?? section.load_kg ?? DEFAULT_SECTION.shelf_load_kg) || DEFAULT_SECTION.shelf_load_kg,
        }))
      : [{ ...DEFAULT_SECTION }],
  }
}

export const mapProjectToFormState = (project) => {
  if (!project) {
    return createInitialFormState()
  }
  const rows = Array.isArray(project.rows) && project.rows.length > 0
    ? project.rows.map(mapRowToState)
    : [{ ...DEFAULT_ROW }]

  return {
    name: project.name || '',
    client_id: project.client_id || null,
    comment: project.comment || '',
    rows,
  }
}

export const buildRowPayload = (row) => ({
  kind: normalizeKind(row.kind),
  upright_height: Number(row.upright_height) || 0,
  depth_mm: Number(row.depth_mm) || 0,
  row_quantity: Number(row.row_quantity) || 1,
  sections: row.sections.map((section) => ({
    length_mm: Number(section.length_mm) || 0,
    qty: Number(section.qty) || 0,
    levels: Number(section.levels) || 0,
    shelf_load_kg: Number(section.shelf_load_kg ?? section.load_kg) || 0,
  })),
})

export const buildProjectPayload = (formState) => ({
  name: formState.name,
  client_id: formState.client_id,
  comment: formState.comment || null,
  rows: formState.rows.map(buildRowPayload),
})

export const calculateProjectTotals = (rows) => {
  return rows.reduce(
    (acc, row) => {
      const quantity = Number(row.row_quantity) || 1
      const rowSections = Array.isArray(row.sections) ? row.sections : []
      rowSections.forEach((section) => {
        const qty = Number(section.qty) || 0
        const levels = Number(section.levels) || 0
        acc.totalSections += qty * quantity
        acc.totalLevels += qty * levels * quantity
      })
      acc.totalRows += quantity
      return acc
    },
    { totalSections: 0, totalLevels: 0, totalRows: 0 }
  )
}
