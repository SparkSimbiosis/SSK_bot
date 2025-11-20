from __future__ import annotations

from math import ceil
from typing import Any, Dict, List, Optional, Tuple, Union

from dataclasses import dataclass

from app.models.crm import Client, Project, RowConfig, RowConfigBase
from app.models.rack import CalculationResponse, RackSpecificationModel, RowOrder, SectionOrder

# Правила подбора перемычек: глубина -> [(макс шаг, макс нагрузка на полку), ...]
CROSSBAR_RULES: Dict[str, Dict[str, List[Tuple[int, int]]]] = {
    "depth_lt_800": {
        "step_load": [
            (500, 1500),
            (700, 1200),
            (900, 900),
            (1100, 600),
            (10**9, 400),
        ]
    },
    "depth_801_1100": {
        "step_load": [
            (500, 1000),
            (700, 800),
            (900, 600),
            (1100, 400),
            (10**9, 200),
        ]
    },
}

# Каталог стандартных рам (стійок)
UPRIGHT_DATA: List[Dict[str, Any]] = [
    {"code": "CI50_FRAME_2000", "height_mm": 2000, "name": "Рама CI50 h=2000 мм"},
    {"code": "CI50_FRAME_2500", "height_mm": 2500, "name": "Рама CI50 h=2500 мм"},
    {"code": "CI50_FRAME_3000", "height_mm": 3000, "name": "Рама CI50 h=3000 мм"},
    {"code": "CI50_FRAME_3500", "height_mm": 3500, "name": "Рама CI50 h=3500 мм"},
    {"code": "CI50_FRAME_4000", "height_mm": 4000, "name": "Рама CI50 h=4000 мм"},
    {"code": "CI50_FRAME_4500", "height_mm": 4500, "name": "Рама CI50 h=4500 мм"},
    {"code": "CI50_FRAME_5000", "height_mm": 5000, "name": "Рама CI50 h=5000 мм"},
]

# Траверсы (код, длина, допустимая нагрузка на пару, профиль)
TRAVERSE_DATA: List[Dict[str, Any]] = [
    {"code": "CI50_TR_1500", "length": 1500, "load": 360, "profile": "40x40x1.5"},
    {"code": "CI50_TR_1800", "length": 1800, "load": 660, "profile": "60x40x1.5"},
    {"code": "CI50_TR_2100", "length": 2100, "load": 480, "profile": "60x40x1.5"},
    {"code": "CI50_TR2_1800", "length": 1800, "load": 453, "profile": "86x40x1.2"},
    {"code": "CI50_TR2_2100", "length": 2100, "load": 388, "profile": "86x40x1.2"},
    {"code": "CI50_TR2_2400", "length": 2400, "load": 550, "profile": "86x40x1.5"},
]

EDGE_OFFSET_MM = 100


@dataclass
class SpecLine:
    code: str
    name: str
    qty: int
    note: str = ""


@dataclass
class CrossbarSpec:
    step_mm: int
    qty_per_shelf: int
    total_qty: int


@dataclass
class RackSpecification:
    frames_qty: int
    shelves_qty: int
    frames: List[SpecLine]
    traverses: List[SpecLine]
    crossbars: Optional[CrossbarSpec]
    boards: List[SpecLine]
    area_m2: float
    warnings: List[str]


def select_upright(upright_height_mm: int) -> Tuple[Optional[Dict[str, Any]], bool]:
    """Return the closest upright equal/above desired height."""
    sorted_uprights = sorted(UPRIGHT_DATA, key=lambda item: item["height_mm"])
    for upright in sorted_uprights:
        if upright["height_mm"] >= upright_height_mm:
            return upright, upright["height_mm"] == upright_height_mm
    return None, False


def select_traverse(length_mm: int, required_kg: int) -> Optional[Dict[str, Any]]:
    candidates = [t for t in TRAVERSE_DATA if t["length"] == length_mm and t["load"] >= required_kg]
    if not candidates:
        return None
    return sorted(candidates, key=lambda item: item["load"])[0]


def pick_crossbar_step(depth_mm: int, shelf_load_kg: int) -> int:
    rules = CROSSBAR_RULES["depth_lt_800"]["step_load"] if depth_mm < 800 else CROSSBAR_RULES["depth_801_1100"]["step_load"]
    for max_step, cap in rules:
        if shelf_load_kg <= cap:
            return max_step
    return rules[-1][0]


def calc_crossbars_per_shelf(length_mm: int, max_step_mm: int) -> int:
    if max_step_mm <= 0:
        return 0
    inner = max(0, length_mm - 2 * EDGE_OFFSET_MM)
    if inner <= 0:
        return 2
    gaps = ceil(inner / max_step_mm)
    inner_crossbars = max(0, gaps - 1)
    return max(2, inner_crossbars + 2)


def _merge_spec_lines(lines: List[SpecLine]) -> List[SpecLine]:
    acc: Dict[Tuple[str, str, str], SpecLine] = {}
    for line in lines:
        key = (line.code, line.name, line.note)
        if key in acc:
            acc[key].qty += line.qty
        else:
            acc[key] = SpecLine(code=line.code, name=line.name, qty=line.qty, note=line.note)
    return list(acc.values())


def build_row_spec(row: RowOrder) -> RackSpecification:
    warnings: List[str] = []
    if not row.sections:
        return RackSpecification(
            frames_qty=0,
            shelves_qty=0,
            frames=[],
            traverses=[],
            crossbars=None,
            boards=[],
            area_m2=0.0,
            warnings=["Відсутні секції для розрахунку."],
        )

    total_sections = sum(section.qty for section in row.sections)
    frames_qty = total_sections + 1

    upr_line: SpecLine
    upright, exact_match = select_upright(row.upright_height_mm)
    if upright:
        note = "" if exact_match else f"Підібрано найближчу стандартну висоту {upright['height_mm']} мм."
        upr_line = SpecLine(code=upright["code"], name=upright["name"], qty=frames_qty, note=note)
        if not exact_match:
            warnings.append(
                f"Висота рами {row.upright_height_mm} мм не є стандартною. Використано {upright['height_mm']} мм."
            )
    else:
        warnings.append(
            f"Не знайдено стандартну раму для висоти {row.upright_height_mm} мм. Потрібне індивідуальне виготовлення."
        )
        upr_line = SpecLine(
            code=f"CUSTOM_FRAME_{row.upright_height_mm}",
            name=f"Рама нестандартна h={row.upright_height_mm} мм",
            qty=frames_qty,
            note="Перевірити можливість виготовлення.",
        )

    traverse_lines: List[SpecLine] = []
    board_lines: List[SpecLine] = []
    total_shelves = 0
    area_m2 = 0.0

    max_shelf_load = max(section.shelf_load_kg for section in row.sections)
    max_length = max(section.length_mm for section in row.sections)
    step_mm = pick_crossbar_step(row.depth_mm, max_shelf_load)
    crossbars_per_shelf = calc_crossbars_per_shelf(max_length, step_mm)

    for section in row.sections:
        traverse = select_traverse(section.length_mm, section.shelf_load_kg)
        if traverse is None:
            warnings.append(
                f"Немає траверси для довжини {section.length_mm} мм з навантаженням {section.shelf_load_kg} кг."
            )
            trav_code = f"TRAVERSE_UNKNOWN_{section.length_mm}"
            trav_name = f"Траверса L={section.length_mm} мм (перевірити у виробництва)"
        else:
            trav_code = traverse["code"]
            trav_name = f"Траверса L={traverse['length']} мм (профіль {traverse['profile']}, до {traverse['load']} кг/пару)"
        traverse_qty = section.qty * section.levels * 2
        traverse_lines.append(SpecLine(code=trav_code, name=trav_name, qty=traverse_qty))

        board_code = f"DSP_{section.length_mm}x{row.depth_mm}"
        board_name = f"Полиця ДСП {section.length_mm}×{row.depth_mm} мм"
        boards_qty = section.qty * section.levels
        board_lines.append(SpecLine(code=board_code, name=board_name, qty=boards_qty))

        area_one = (section.length_mm * row.depth_mm) / 1_000_000.0
        area_m2 += area_one * section.qty * section.levels
        total_shelves += boards_qty

        if traverse and traverse["load"] < section.shelf_load_kg:
            warnings.append(
                f"Перевищення навантаження: секція L={section.length_mm} мм, потрібно {section.shelf_load_kg} кг, траверса {traverse['code']} допускає {traverse['load']} кг."
            )

    crossbars_total = crossbars_per_shelf * total_shelves if crossbars_per_shelf > 0 else 0
    crossbars = (
        CrossbarSpec(step_mm=step_mm, qty_per_shelf=crossbars_per_shelf, total_qty=crossbars_total)
        if crossbars_total > 0
        else None
    )

    spec = RackSpecification(
        frames_qty=frames_qty,
        shelves_qty=total_shelves,
        frames=_merge_spec_lines([upr_line]),
        traverses=_merge_spec_lines(traverse_lines),
        crossbars=crossbars,
        boards=_merge_spec_lines(board_lines),
        area_m2=round(area_m2, 3),
        warnings=warnings,
    )

    return scale_spec(spec, row.row_quantity)


def scale_spec(spec: RackSpecification, multiplier: int) -> RackSpecification:
    if multiplier <= 1:
        return spec

    return RackSpecification(
        frames_qty=spec.frames_qty * multiplier,
        shelves_qty=spec.shelves_qty * multiplier,
        frames=[SpecLine(code=line.code, name=line.name, qty=line.qty * multiplier, note=line.note) for line in spec.frames],
        traverses=[SpecLine(code=line.code, name=line.name, qty=line.qty * multiplier, note=line.note) for line in spec.traverses],
        crossbars=CrossbarSpec(
            step_mm=spec.crossbars.step_mm,
            qty_per_shelf=spec.crossbars.qty_per_shelf,
            total_qty=spec.crossbars.total_qty * multiplier,
        )
        if spec.crossbars
        else None,
        boards=[SpecLine(code=line.code, name=line.name, qty=line.qty * multiplier, note=line.note) for line in spec.boards],
        area_m2=round(spec.area_m2 * multiplier, 3),
        warnings=list(spec.warnings),
    )


def merge_specs(specs: List[RackSpecification]) -> RackSpecification:
    if not specs:
        return RackSpecification(
            frames_qty=0,
            shelves_qty=0,
            frames=[],
            traverses=[],
            crossbars=None,
            boards=[],
            area_m2=0.0,
            warnings=[],
        )

    frames_qty = 0
    shelves_qty = 0
    area_m2 = 0.0
    frames: List[SpecLine] = []
    traverses: List[SpecLine] = []
    boards: List[SpecLine] = []
    warnings: List[str] = []
    crossbar_totals: Dict[int, CrossbarSpec] = {}

    for spec in specs:
        frames_qty += spec.frames_qty
        shelves_qty += spec.shelves_qty
        area_m2 += spec.area_m2
        frames.extend(spec.frames)
        traverses.extend(spec.traverses)
        boards.extend(spec.boards)
        warnings.extend(spec.warnings)
        if spec.crossbars:
            step = spec.crossbars.step_mm
            if step not in crossbar_totals:
                crossbar_totals[step] = CrossbarSpec(
                    step_mm=spec.crossbars.step_mm,
                    qty_per_shelf=spec.crossbars.qty_per_shelf,
                    total_qty=spec.crossbars.total_qty,
                )
            else:
                crossbar_totals[step].total_qty += spec.crossbars.total_qty

    merged_crossbars = None
    if crossbar_totals:
        best_step = min(crossbar_totals.keys())
        aggregate = crossbar_totals[best_step]
        merged_crossbars = CrossbarSpec(
            step_mm=aggregate.step_mm,
            qty_per_shelf=aggregate.qty_per_shelf,
            total_qty=aggregate.total_qty,
        )

    return RackSpecification(
        frames_qty=frames_qty,
        shelves_qty=shelves_qty,
        frames=_merge_spec_lines(frames),
        traverses=_merge_spec_lines(traverses),
        crossbars=merged_crossbars,
        boards=_merge_spec_lines(boards),
        area_m2=round(area_m2, 3),
        warnings=warnings,
    )


def spec_to_dict(spec: RackSpecification) -> Dict[str, Any]:
    return {
        "frames_qty": spec.frames_qty,
        "shelves_qty": spec.shelves_qty,
        "frames": [spec_line_to_dict(line) for line in spec.frames],
        "traverses": [spec_line_to_dict(line) for line in spec.traverses],
        "crossbars": {
            "step_mm": spec.crossbars.step_mm,
            "qty_per_shelf": spec.crossbars.qty_per_shelf,
            "total_qty": spec.crossbars.total_qty,
        }
        if spec.crossbars
        else None,
        "boards": [spec_line_to_dict(line) for line in spec.boards],
        "area_m2": spec.area_m2,
        "warnings": spec.warnings,
    }


def spec_line_to_dict(line: SpecLine) -> Dict[str, Any]:
    return {"code": line.code, "name": line.name, "qty": line.qty, "note": line.note}


def format_summary(spec: RackSpecification, title: str = "ряду") -> str:
    parts: List[str] = []
    parts.append(f"✅ Розрахунок спецификації {title}")
    parts.append(f"• Рам: {spec.frames_qty} шт")
    if spec.frames:
        for frame in spec.frames:
            parts.append(f"  - {frame.code} — {frame.qty} шт ({frame.name})")
    parts.append(f"• Полок (ДСП): {spec.shelves_qty} шт")
    if spec.crossbars:
        parts.append(
            f"• Перемички: крок ≤ {spec.crossbars.step_mm} мм → {spec.crossbars.qty_per_shelf} шт/полку, всього {spec.crossbars.total_qty} шт"
        )
    parts.append(f"• Площа зберігання: {spec.area_m2} м²")

    if spec.traverses:
        parts.append("\n🧱 Траверси:")
        for t in spec.traverses:
            parts.append(f"  - {t.code} — {t.qty} шт")

    if spec.boards:
        parts.append("\n🪵 Полки (ДСП):")
        for b in spec.boards:
            parts.append(f"  - {b.code} — {b.qty} шт")

    if spec.warnings:
        parts.append("\n⚠️ Попередження:")
        for warning in spec.warnings:
            parts.append(f"  - {warning}")

    return "\n".join(parts)


def row_config_to_order(config: Union[RowConfig, RowConfigBase]) -> RowOrder:
    return RowOrder(
        kind=config.kind,
        depth_mm=config.depth_mm,
        upright_height_mm=config.upright_height_mm,
        sections=[
            SectionOrder(
                length_mm=section.length_mm,
                qty=section.qty,
                levels=section.levels,
                shelf_load_kg=section.shelf_load_kg,
            )
            for section in config.sections
        ],
        row_quantity=config.row_quantity,
    )


def generate_rack_spec(row: RowOrder, excel_path: str = "data/out/spec.xlsx") -> Tuple[RackSpecification, str, str]:
    spec = build_row_spec(row)
    from app.services.excel_exporter import export_spec_to_excel

    xlsx_path = export_spec_to_excel(spec, excel_path)
    summary = format_summary(spec)
    return spec, xlsx_path, summary


def build_calculation_response(
    row: RowOrder,
    client: Optional[Client] = None,
    project: Optional[Project] = None,
    excel_path: str = "data/out/spec.xlsx",
) -> Tuple[CalculationResponse, str]:
    spec, xlsx_path, summary = generate_rack_spec(row, excel_path=excel_path)
    spec_model = RackSpecificationModel(**spec_to_dict(spec))
    response = CalculationResponse(client=client, project=project, spec=spec_model, summary_text=summary)
    return response, xlsx_path

