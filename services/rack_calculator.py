# rack_calculator_v2.py
# -*- coding: utf-8 -*-
"""
Расчёт спецификации стеллажного ряда (серия CИ50) + Excel-выгрузка.
Готово к встраиванию в Telegram-бот:
  - вызывай generate_rack_spec(row: RowOrder, excel_path='data/out/spec.xlsx')
  - получишь: (spec: RackSpecification, xlsx_path: str, summary_text: str)
Зависимости: pandas, openpyxl (у тебя уже стоят).
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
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


# -----------------------------
# EXCEL-ВЫГРУЗКА + ФОРМАТИРОВАНИЕ
# -----------------------------

def export_spec_to_excel(spec: RackSpecification, path: str = "data/out/spec.xlsx") -> str:
    """
    Выгружает спецификацию в Excel (лист 'Спецификация' + 'Итоги').
    """
    os.makedirs(os.path.dirname(path), exist_ok=True)

    rows: List[Dict] = []
    # Рамы
    rows.append({"Код": "FRAME_C50", "Наименование": "Рама серия CИ50 (высота по проекту)", "Кол-во": spec.frames_qty, "Примечание": ""})
    # Траверсы
    for t in spec.traverses:
        rows.append({"Код": t.code, "Наименование": t.name, "Кол-во": t.qty, "Примечание": t.note})
    # Перемычки
    if spec.crossbars and spec.crossbars.total_qty > 0:
        rows.append({
            "Код": "CROSSBAR_40x20x1.5",
            "Наименование": f"Перемычка 40×20×1.5 (шаг ≤ {spec.crossbars.step_mm} мм, {spec.crossbars.qty_per_shelf} шт/полку)",
            "Кол-во": spec.crossbars.total_qty,
            "Примечание": "",
        })
    # Полки (ДСП)
    for b in spec.boards:
        rows.append({"Код": b.code, "Наименование": b.name, "Кол-во": b.qty, "Примечание": b.note})

    df = pd.DataFrame(rows)

    # Итоги
    it_rows = [
        {"Показатель": "Рам (шт.)", "Значение": spec.frames_qty},
        {"Показатель": "Полок (шт.)", "Значение": spec.shelves_qty},
        {"Показатель": "Площадь полочного хранения (м²)", "Значение": spec.area_m2},
        {"Показатель": "Перемычки, шт/полку", "Значение": spec.crossbars.qty_per_shelf if spec.crossbars else 0},
        {"Показатель": "Перемычки, всего (шт.)", "Значение": spec.crossbars.total_qty if spec.crossbars else 0},
    ]
    df2 = pd.DataFrame(it_rows)

    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Спецификация")
        df2.to_excel(writer, index=False, sheet_name="Итоги")

        # Немного ширины колонок
        ws1 = writer.sheets["Спецификация"]
        ws1.column_dimensions["A"].width = 24
        ws1.column_dimensions["B"].width = 72
        ws1.column_dimensions["C"].width = 12
        ws1.column_dimensions["D"].width = 16

        ws2 = writer.sheets["Итоги"]
        ws2.column_dimensions["A"].width = 38
        ws2.column_dimensions["B"].width = 18

    return path


def format_summary(spec: RackSpecification) -> str:
    """
    Короткое текстовое резюме для отправки в чат (Telegram).
    """
    parts: List[str] = []
    parts.append("✅ Расчёт спецификации ряда")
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
# ХУК ДЛЯ БОТА
# -----------------------------

def generate_rack_spec(row: RowOrder, excel_path: str = "data/out/spec.xlsx") -> Tuple[RackSpecification, str, str]:
    """
    Главный вызов:
      - считает спецификацию,
      - сохраняет Excel,
      - возвращает (spec, xlsx_path, summary_text)
    """
    spec = build_row_spec(row)
    xlsx = export_spec_to_excel(spec, excel_path)
    summary = format_summary(spec)
    return spec, xlsx, summary


# -----------------------------
# ДЕМО
# -----------------------------
if __name__ == "__main__":
    demo = RowOrder(
        kind="CИ50",
        depth_mm=600,
        sections=[
            SectionOrder(length_mm=1800, qty=2, levels=3, shelf_load_kg=500),
            SectionOrder(length_mm=2100, qty=1, levels=4, shelf_load_kg=400),
        ],
    )
    spec_, xlsx_, txt_ = generate_rack_spec(demo, "data/out/spec_demo.xlsx")
    print(txt_)
    print(f"\n📄 Excel: {xlsx_}")
