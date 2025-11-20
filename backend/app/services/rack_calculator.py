# rack_calculator.py
# -*- coding: utf-8 -*-
"""
Расчёт спецификации стеллажного ряда (серия CИ50) + Excel-выгрузка.
Мигрировано в Backend API.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple, Any
from math import ceil
import os

import pandas as pd

# -----------------------------
# ДАННЫЕ (из твоей таблицы/фото)
# -----------------------------

# Правила подбора перемычек: глубина -> [(макс шаг, макс нагрузка на полку), ...]
CROSSBAR_RULES: Dict[str, Dict[str, List[Tuple[int, int]]]] = {
    # Глубина полки <800 мм
    "depth_lt_800": {
        "step_load": [
            (500, 1500),
            (700, 1200),
            (900, 900),
            (1100, 600),
            (10**9, 400),   # >1100 мм
        ]
    },
    # Глубина полки 801–1100 мм
    "depth_801_1100": {
        "step_load": [
            (500, 1000),
            (700, 800),
            (900, 600),
            (1100, 400),
            (10**9, 200),   # >1100 мм
        ]
    },
}

# Траверсы (код, длина, допустимая нагрузка на пару, профиль)
TRAVERSE_DATA: List[Dict] = [
    {"code": "CИ50 тр. 1500", "length": 1500, "load": 360, "profile": "40x40x1.5"},
    {"code": "CИ50 тр. 2100", "length": 2100, "load": 480, "profile": "60x40x1.5"},
    {"code": "CИ50 тр. 1800", "length": 1800, "load": 660, "profile": "60x40x1.5"},
    {"code": "CИ50 2 1800",  "length": 1800, "load": 453, "profile": "86x40x1.2"},
    {"code": "CИ50 2 2100",  "length": 2100, "load": 388, "profile": "86x40x1.2"},
    {"code": "CИ50 2 2400",  "length": 2400, "load": 550, "profile": "86x40x1.5"},
]

# Отступ от краёв полки до первой/последней перемычки (мм) — чтобы шаг внутри не превышал допустимый
EDGE_OFFSET_MM = 100


# -----------------------------
# МОДЕЛИ ДАННЫХ
# -----------------------------

@dataclass
class SectionOrder:
    """Секция/под-тип в ряду: длина L, количество секций, уровни хранения, нагрузка на полку (кг)."""
    length_mm: int
    qty: int
    levels: int
    shelf_load_kg: int

@dataclass
class RowOrder:
    """Ряд стеллажа (паллетный или полочный). Сейчас логика общая от нагрузки на полку."""
    kind: str                 # "PALLET" | "SHELF" | "CИ50" (произвольно — для подписи)
    depth_mm: int
    sections: List[SectionOrder]
    upright_height: int = 0
    row_quantity: int = 1

@dataclass
class SpecLine:
    code: str
    name: str
    qty: int
    note: str = ""

@dataclass
class CrossbarSpec:
    step_mm: int                 # выбранный макс. шаг (мм)
    qty_per_shelf: int           # шт./полку
    total_qty: int               # всего шт.

@dataclass
class RackSpecification:
    frames_qty: int              # рам на ряд (Σсекций + 1)
    shelves_qty: int             # всего полок (Σ секций * уровни)
    traverses: List[SpecLine]    # агрегированные траверсы
    crossbars: Optional[CrossbarSpec]
    boards: List[SpecLine]       # ДСП настилы
    area_m2: float               # площадь полочного хранения
    warnings: List[str]


def scale_spec(spec: RackSpecification, multiplier: int) -> RackSpecification:
    """
    Масштабировать спецификацию на количество идентичных рядов.
    """
    if multiplier <= 1:
        return spec

    traverses = [
        SpecLine(code=line.code, name=line.name, qty=line.qty * multiplier, note=line.note)
        for line in spec.traverses
    ]
    boards = [
        SpecLine(code=line.code, name=line.name, qty=line.qty * multiplier, note=line.note)
        for line in spec.boards
    ]

    crossbars = None
    if spec.crossbars:
        crossbars = CrossbarSpec(
            step_mm=spec.crossbars.step_mm,
            qty_per_shelf=spec.crossbars.qty_per_shelf,
            total_qty=spec.crossbars.total_qty * multiplier,
        )

    return RackSpecification(
        frames_qty=spec.frames_qty * multiplier,
        shelves_qty=spec.shelves_qty * multiplier,
        traverses=traverses,
        crossbars=crossbars,
        boards=boards,
        area_m2=round(spec.area_m2 * multiplier, 3),
        warnings=list(spec.warnings),
    )


def merge_specs(specs: List[RackSpecification]) -> RackSpecification:
    """
    Объединить несколько спецификаций в одну (для проекта).
    """
    if not specs:
        return RackSpecification(
            frames_qty=0,
            shelves_qty=0,
            traverses=[],
            crossbars=None,
            boards=[],
            area_m2=0.0,
            warnings=[],
        )

    total_frames = 0
    total_shelves = 0
    total_area = 0.0
    traverses: List[SpecLine] = []
    boards: List[SpecLine] = []
    warnings: List[str] = []
    crossbars_total: Dict[int, CrossbarSpec] = {}

    for spec in specs:
        total_frames += spec.frames_qty
        total_shelves += spec.shelves_qty
        total_area += spec.area_m2
        traverses.extend(spec.traverses)
        boards.extend(spec.boards)
        warnings.extend(spec.warnings)
        if spec.crossbars:
            step = spec.crossbars.step_mm
            if step not in crossbars_total:
                crossbars_total[step] = CrossbarSpec(
                    step_mm=spec.crossbars.step_mm,
                    qty_per_shelf=spec.crossbars.qty_per_shelf,
                    total_qty=spec.crossbars.total_qty,
                )
            else:
                crossbars_total[step].total_qty += spec.crossbars.total_qty

    merged_crossbars = None
    if crossbars_total:
        # Используем минимальный шаг как наиболее строгий
        best_step = min(crossbars_total.keys())
        aggregated = crossbars_total[best_step]
        merged_crossbars = CrossbarSpec(
            step_mm=aggregated.step_mm,
            qty_per_shelf=aggregated.qty_per_shelf,
            total_qty=aggregated.total_qty,
        )

    traverses_merged = _merge_spec_lines(traverses)
    boards_merged = _merge_spec_lines(boards)

    return RackSpecification(
        frames_qty=total_frames,
        shelves_qty=total_shelves,
        traverses=traverses_merged,
        crossbars=merged_crossbars,
        boards=boards_merged,
        area_m2=round(total_area, 3),
        warnings=warnings,
    )


def spec_to_dict(spec: RackSpecification) -> Dict[str, Any]:
    """
    Сериализация спецификации в словарь для сохранения в JSON.
    """
    return {
        "frames_qty": spec.frames_qty,
        "shelves_qty": spec.shelves_qty,
        "traverses": [
            {"code": line.code, "name": line.name, "qty": line.qty, "note": line.note}
            for line in spec.traverses
        ],
        "crossbars": {
            "step_mm": spec.crossbars.step_mm,
            "qty_per_shelf": spec.crossbars.qty_per_shelf,
            "total_qty": spec.crossbars.total_qty,
        } if spec.crossbars else None,
        "boards": [
            {"code": line.code, "name": line.name, "qty": line.qty, "note": line.note}
            for line in spec.boards
        ],
        "area_m2": spec.area_m2,
        "warnings": spec.warnings,
    }


# -----------------------------
# ПОДБОР/РАСЧЁТ
# -----------------------------

def select_traverse(length_mm: int, required_kg: int) -> Optional[Dict]:
    """
    Подбор траверсы по длине и требуемой нагрузке на ПАРУ траверс.
    Возвращает словарь с данными траверсы или None.
    Стратегия — минимально достаточная грузоподъёмность.
    """
    candidates = [t for t in TRAVERSE_DATA if t["length"] == length_mm and t["load"] >= required_kg]
    if not candidates:
        return None
    return sorted(candidates, key=lambda t: t["load"])[0]


def pick_crossbar_step(depth_mm: int, shelf_load_kg: int) -> int:
    """
    Определить максимально допустимый шаг перемычек (мм) по глубине и нагрузке на полку.
    """
    rules = CROSSBAR_RULES["depth_lt_800"]["step_load"] if depth_mm < 800 else CROSSBAR_RULES["depth_801_1100"]["step_load"]
    for max_step, cap in rules:
        if shelf_load_kg <= cap:
            return max_step
    return rules[-1][0]  # fallback


def calc_crossbars_per_shelf(length_mm: int, max_step_mm: int) -> int:
    """
    Количество перемычек на полку по длине L и максимальному шагу.
    Модель: требуемо, чтобы расстояние между соседними перемычками и от краёв (с учётом EDGE_OFFSET_MM)
    не превышало max_step_mm. Возвращаем минимум 2 (по краям), если нагрузка есть.
    """
    if max_step_mm <= 0:
        return 0
    # Эффективная длина внутри краёв:
    inner = max(0, length_mm - 2 * EDGE_OFFSET_MM)

    # Если полка короткая, всё равно ставим минимум 2 (для надёжности/симметрии)
    if inner <= 0:
        return 2

    # Кол-во внутренних промежутков, укладывающихся по шагу
    gaps = ceil(inner / max_step_mm)
    # Внутренних перемычек на один меньше, чем промежутков
    inner_crossbars = max(0, gaps - 1)
    # +2 фиктивных «краевых опор» как перемычки (консервативно)
    return max(2, inner_crossbars + 2)


def _merge_spec_lines(lines: List[SpecLine]) -> List[SpecLine]:
    acc: Dict[str, SpecLine] = {}
    for l in lines:
        key = (l.code, l.name, l.note)
        if key in acc:
            acc[key].qty += l.qty
        else:
            acc[key] = SpecLine(code=l.code, name=l.name, qty=l.qty, note=l.note)
    return list(acc.values())


def build_row_spec(row: RowOrder) -> RackSpecification:
    """
    Формирует спецификацию по одному ряду и считает площадь.
    """
    warnings: List[str] = []
    if not row.sections:
        return RackSpecification(
            frames_qty=0, shelves_qty=0, traverses=[], crossbars=None, boards=[], area_m2=0.0, warnings=["Нет секций"]
        )

    # Рамы: на Σ секций -> Σ + 1 рам (один ряд)
    total_sections = sum(s.qty for s in row.sections)
    frames_qty = total_sections + 1

    # Полки и траверсы
    traverse_lines: List[SpecLine] = []
    board_lines: List[SpecLine] = []
    total_shelves = 0
    area_m2 = 0.0

    # Для расчёта перемычек (консервативно) — берём максимальную нагрузку и максимальную длину
    max_shelf_load = max(s.shelf_load_kg for s in row.sections)
    max_length = max(s.length_mm for s in row.sections)

    # Подбор шага перемычек по «худшему» случаю
    step_mm = pick_crossbar_step(row.depth_mm, max_shelf_load)
    crossbars_per_shelf = calc_crossbars_per_shelf(max_length, step_mm)
    # Итог по перемычкам посчитаем после того, как узнаем total_shelves

    for s in row.sections:
        # Траверсы — подбор по паре
        selected = select_traverse(s.length_mm, s.shelf_load_kg)
        if selected is None:
            warnings.append(
                f"Нет траверсы для L={s.length_mm} при требуемой нагрузке {s.shelf_load_kg} кг/пару."
            )
            trav_code = f"TRAVERSE_{s.length_mm}_UNKNOWN"
            trav_name = f"Траверса L={s.length_mm} (серия CИ50)"
        else:
            trav_code = selected["code"]
            trav_name = f"Траверса L={selected['length']} (серия CИ50, проф. {selected['profile']}, доп. {selected['load']} кг/пару)"

        # На уровне 2 шт/секцию
        traverse_qty = s.qty * s.levels * 2
        traverse_lines.append(SpecLine(code=trav_code, name=trav_name, qty=traverse_qty))

        # Полка ДСП — 1 шт/уровень/секцию
        board_code = f"DSP_{s.length_mm}x{row.depth_mm}"
        board_name = f"Полка ДСП {s.length_mm}×{row.depth_mm} мм"
        boards_qty = s.qty * s.levels
        board_lines.append(SpecLine(code=board_code, name=board_name, qty=boards_qty))

        # Суммарная площадь
        area_one = (s.length_mm * row.depth_mm) / 1_000_000.0
        area_m2 += area_one * s.qty * s.levels
        total_shelves += boards_qty

        # Доп. проверка на превышение (если подобралась траверса)
        if selected and selected["load"] < s.shelf_load_kg:
            warnings.append(
                f"Превышение нагрузки: секция L={s.length_mm}, требуется {s.shelf_load_kg} кг, траверса {selected['code']} допускает {selected['load']} кг."
            )

    # Перемычки — одинаково для всех полок ряда (по «худшему» случаю)
    crossbars_total = crossbars_per_shelf * total_shelves if crossbars_per_shelf > 0 else 0
    crossbars = CrossbarSpec(step_mm=step_mm, qty_per_shelf=crossbars_per_shelf, total_qty=crossbars_total)

    # Агрегация одинаковых позиций
    traverses_merged = _merge_spec_lines(traverse_lines)
    boards_merged = _merge_spec_lines(board_lines)

    return RackSpecification(
        frames_qty=frames_qty,
        shelves_qty=total_shelves,
        traverses=traverses_merged,
        crossbars=crossbars,
        boards=boards_merged,
        area_m2=round(area_m2, 3),
        warnings=warnings,
    )


def format_summary(spec: RackSpecification, title: str = "ряда") -> str:
    """
    Короткое текстовое резюме для отправки в API ответ.
    """
    parts: List[str] = []
    parts.append(f"✅ Расчёт спецификации {title}")
    parts.append(f"• Рам: {spec.frames_qty} шт")
    parts.append(f"• Полок (ДСП): {spec.shelves_qty} шт")
    if spec.crossbars:
        parts.append(f"• Перемычки: шаг ≤ {spec.crossbars.step_mm} мм → {spec.crossbars.qty_per_shelf} шт/полку, всего {spec.crossbars.total_qty} шт")
    parts.append(f"• Площадь хранения: {spec.area_m2} м²")

    if spec.traverses:
        parts.append("\n🧱 Траверсы:")
        for t in spec.traverses:
            parts.append(f"  - {t.code} — {t.qty} шт")

    if spec.boards:
        parts.append("\n🪵 Полки (ДСП):")
        for b in spec.boards:
            parts.append(f"  - {b.code} — {b.qty} шт")

    if spec.warnings:
        parts.append("\n⚠️ Предупреждения:")
        for w in spec.warnings:
            parts.append(f"  - {w}")

    return "\n".join(parts)


# -----------------------------
# ХУК ДЛЯ API
# -----------------------------

def generate_rack_spec(row: RowOrder, excel_path: str = "data/out/spec.xlsx") -> Tuple[RackSpecification, str, str]:
    """
    Главный вызов:
      - считает спецификацию,
      - сохраняет Excel,
      - возвращает (spec, xlsx_path, summary_text)
    """
    spec = build_row_spec(row)
    # Импорт здесь, чтобы избежать циклических зависимостей
    from app.services.excel_exporter import export_spec_to_excel
    xlsx = export_spec_to_excel(spec, excel_path)
    summary = format_summary(spec)
    return spec, xlsx, summary

