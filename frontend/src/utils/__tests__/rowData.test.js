import { describe, it, expect } from 'vitest'
import {
  DEFAULT_SECTION,
  DEFAULT_ROW,
  buildProjectPayload,
  mapProjectToFormState,
  calculateProjectTotals,
  normalizeKind,
} from '../rowData'

describe('rowData utilities', () => {
  it('normalizes kind values', () => {
    expect(normalizeKind('pallet')).toBe('PALLET')
    expect(normalizeKind('SHELF')).toBe('SHELF')
    expect(normalizeKind('CИ50')).toBe('PALLET')
    expect(normalizeKind('unknown')).toBe('PALLET')
    expect(normalizeKind()).toBe('PALLET')
  })

  it('builds project payload with rows', () => {
    const formState = {
      name: 'Project',
      client_id: 1,
      rows: [
        {
          kind: 'PALLET',
          upright_height: 9000,
          depth_mm: 1100,
          row_quantity: 2,
          sections: [
            { length_mm: 2700, qty: 2, levels: 3, shelf_load_kg: 800 },
            { length_mm: 1800, qty: 1, levels: 4, shelf_load_kg: 500 },
          ],
        },
      ],
    }

    const payload = buildProjectPayload(formState)
    expect(payload.name).toBe('Project')
    expect(payload.client_id).toBe(1)
    expect(payload.rows).toHaveLength(1)
    expect(payload.rows[0].row_quantity).toBe(2)
    expect(payload.rows[0].sections[0]).toEqual({
      length_mm: 2700,
      qty: 2,
      levels: 3,
      shelf_load_kg: 800,
    })
  })

  it('maps project to form state with defaults', () => {
    const project = {
      name: 'Test Project',
      client_id: 5,
      rows: [
        {
          kind: 'SHELF',
          depth_mm: 900,
          upright_height: 7000,
          row_quantity: 1,
          sections: [
            { length_mm: 2000, qty: 1, levels: 3, shelf_load_kg: 400 },
          ],
        },
      ],
    }

    const form = mapProjectToFormState(project)
    expect(form.name).toBe('Test Project')
    expect(form.client_id).toBe(5)
    expect(form.rows).toHaveLength(1)
    expect(form.rows[0].kind).toBe('SHELF')
    expect(form.rows[0].depth_mm).toBe(900)
    expect(form.rows[0].sections[0].shelf_load_kg).toBe(400)
  })

  it('provides default section when project has no sections', () => {
    const form = mapProjectToFormState({ name: 'Empty', rows: [] })
    expect(form.rows).toHaveLength(1)
    expect(form.rows[0].sections).toHaveLength(1)
    expect(form.rows[0].sections[0].length_mm).toBe(DEFAULT_SECTION.length_mm)
  })

  it('calculates project totals correctly', () => {
    const totals = calculateProjectTotals([
      {
        ...DEFAULT_ROW,
        row_quantity: 2,
        sections: [
          { qty: 2, levels: 3 },
          { qty: 1, levels: 4 },
        ],
      },
    ])
    expect(totals.totalRows).toBe(2)
    expect(totals.totalSections).toBe(6)
    expect(totals.totalLevels).toBe(2 * (2 * 3 + 1 * 4))
  })
})
