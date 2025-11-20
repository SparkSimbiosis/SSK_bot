from __future__ import annotations

import os
from typing import List

import pandas as pd

from app.services.rack_calculator import RackSpecification, SpecLine


def _spec_lines_to_rows(lines: List[SpecLine]) -> List[dict]:
    return [
        {"Код": line.code, "Наименование": line.name, "Кол-во": line.qty, "Примітка": line.note or ""}
        for line in lines
    ]


def export_spec_to_excel(spec: RackSpecification, path: str = "data/out/spec.xlsx") -> str:
    """
    Export specification into Excel workbook with two sheets: Спецификация and Підсумки.
    """
    os.makedirs(os.path.dirname(path), exist_ok=True)

    rows: List[dict] = []
    rows.extend(_spec_lines_to_rows(spec.frames))
    rows.extend(_spec_lines_to_rows(spec.traverses))
    if spec.crossbars and spec.crossbars.total_qty > 0:
        rows.append(
            {
                "Код": "CI50_CROSSBAR_40x20",
                "Наименование": f"Перемичка 40×20×1.5 (крок ≤ {spec.crossbars.step_mm} мм, {spec.crossbars.qty_per_shelf} шт/полку)",
                "Кол-во": spec.crossbars.total_qty,
                "Примітка": "",
            }
        )
    rows.extend(_spec_lines_to_rows(spec.boards))

    df = pd.DataFrame(rows)

    summary_rows = [
        {"Показник": "Рам (шт.)", "Значення": spec.frames_qty},
        {"Показник": "Полок (шт.)", "Значення": spec.shelves_qty},
        {"Показник": "Площа зберігання (м²)", "Значення": spec.area_m2},
        {
            "Показник": "Перемички, шт/полку",
            "Значення": spec.crossbars.qty_per_shelf if spec.crossbars else 0,
        },
        {
            "Показник": "Перемички, всього (шт.)",
            "Значення": spec.crossbars.total_qty if spec.crossbars else 0,
        },
    ]
    df_summary = pd.DataFrame(summary_rows)

    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Специфікація", index=False)
        df_summary.to_excel(writer, sheet_name="Підсумки", index=False)

        ws_spec = writer.sheets["Специфікація"]
        ws_spec.column_dimensions["A"].width = 28
        ws_spec.column_dimensions["B"].width = 72
        ws_spec.column_dimensions["C"].width = 14
        ws_spec.column_dimensions["D"].width = 16

        ws_summary = writer.sheets["Підсумки"]
        ws_summary.column_dimensions["A"].width = 38
        ws_summary.column_dimensions["B"].width = 18

    return path

