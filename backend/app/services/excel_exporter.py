"""
Excel exporter for rack specifications
"""
import pandas as pd
import os
from app.services.rack_calculator import RackSpecification


def export_spec_to_excel(spec: RackSpecification, path: str = "data/out/spec.xlsx") -> str:
    """
    Выгружает спецификацию в Excel (лист 'Спецификация' + 'Итоги').
    """
    os.makedirs(os.path.dirname(path), exist_ok=True)

    rows: list[dict] = []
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

