import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.chart import BarChart, Reference
import os
from datetime import datetime

class ExcelExporter:
    def __init__(self):
        self.wb = None
        self.ws = None
        
    def create_pallet_specification(self, params, calculation_result, filename="specification.xlsx"):
        """Создание спецификации для паллетных стеллажей"""
        self.wb = Workbook()
        self.ws = self.wb.active
        self.ws.title = "Спецификация паллетных стеллажей"
        
        # Заголовок
        self.ws.merge_cells('A1:E1')
        title_cell = self.ws['A1']
        title_cell.value = f"СПЕЦИФИКАЦИЯ ПАЛЛЕТНЫХ СТЕЛЛАЖЕЙ SSK"
        title_cell.font = Font(size=16, bold=True)
        title_cell.alignment = Alignment(horizontal='center')
        
        # Информация о проекте
        project_info = [
            ["Параметр", "Значение"],
            ["Тип паллеты", params['pallet_type']],
            ["Вес паллеты, кг", params['pallet_weight']],
            ["Количество ярусов", params['levels']],
            ["Высота паллеты, мм", params['pallet_height']],
            ["Количество рядов", params['rows']],
            ["Длина ряда, мм", params['row_length']],
            ["Ширина проезда, мм", params.get('corridor_width', 2500)],
            ["Общая вместимость, паллет", calculation_result['total_capacity']],
            ["Объем хранения, м³", round(calculation_result['storage_volume'], 2)]
        ]
        
        for i, (param, value) in enumerate(project_info, start=3):
            self.ws[f'A{i}'] = param
            self.ws[f'B{i}'] = value
        
        # Пустая строка
        empty_row = len(project_info) + 3
        
        # Спецификация материалов
        materials_header = ["Позиция", "Профиль", "Количество", "Примечание"]
        self.ws.append([])
        materials_row = empty_row + 1
        
        for i, header in enumerate(materials_header, start=1):
            cell = self.ws.cell(row=materials_row, column=i)
            cell.value = header
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="DDDDDD", end_color="DDDDDD", fill_type="solid")
        
        materials_data = [
            ["Рамы", calculation_result['frame_profile']['Профиль'], calculation_result['frames_count'], "Несущие стойки"],
            ["Траверсы", calculation_result['beam_profile']['Профиль'], calculation_result['beams_count'], "Опоры паллет"],
            ["Перемычки", calculation_result['crossbar_profile']['Профиль'], calculation_result['crossbars_count'], "Соединительные элементы"],
            ["Крепеж", "Комплект метизов", calculation_result['frames_count'] // 2, "Болты, гайки, шайбы"]
        ]
        
        for i, material in enumerate(materials_data, start=materials_row + 1):
            for j, value in enumerate(material, start=1):
                self.ws.cell(row=i, column=j, value=value)
        
        # Итоговая информация
        total_row = materials_row + len(materials_data) + 2
        self.ws[f'A{total_row}'] = "ИТОГО элементов:"
        self.ws[f'C{total_row}'] = sum([calculation_result['frames_count'], 
                                       calculation_result['beams_count'], 
                                       calculation_result['crossbars_count']])
        
        # Дата генерации
        date_row = total_row + 1
        self.ws[f'A{date_row}'] = f"Сгенерировано: {datetime.now().strftime('%d.%m.%Y %H:%M')}"
        
        # Автоподбор ширины столбцов
        for column in self.ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = (max_length + 2)
            self.ws.column_dimensions[column_letter].width = adjusted_width
        
        # Сохранение файла
        os.makedirs('media/generated_images', exist_ok=True)
        filepath = f"media/generated_images/{filename}"
        self.wb.save(filepath)
        
        return filepath
    
    def create_shelf_specification(self, params, calculation_result, filename="shelf_specification.xlsx"):
        """Создание спецификации для полочных стеллажей"""
        self.wb = Workbook()
        self.ws = self.wb.active
        self.ws.title = "Спецификация полочных стеллажей"
        
        # Заголовок
        self.ws.merge_cells('A1:E1')
        title_cell = self.ws['A1']
        title_cell.value = f"СПЕЦИФИКАЦИЯ ПОЛОЧНЫХ СТЕЛЛАЖЕЙ SSK"
        title_cell.font = Font(size=16, bold=True)
        title_cell.alignment = Alignment(horizontal='center')
        
        # Информация о проекте
        project_info = [
            ["Параметр", "Значение"],
            ["Размер ячейки, мм", f"{params['shelf_width']}×{params['shelf_depth']}×{params['shelf_height']}"],
            ["Нагрузка на полку, кг", params['shelf_load']],
            ["Количество ярусов", params['levels']],
            ["Количество секций", params['sections']],
            ["Общее количество полок", calculation_result['total_shelves']],
            ["Объем хранения, м³", round(calculation_result['storage_volume'], 2)]
        ]
        
        for i, (param, value) in enumerate(project_info, start=3):
            self.ws[f'A{i}'] = param
            self.ws[f'B{i}'] = value
        
        # Спецификация материалов
        empty_row = len(project_info) + 3
        materials_header = ["Позиция", "Профиль", "Количество", "Примечание"]
        
        self.ws.append([])
        materials_row = empty_row + 1
        
        for i, header in enumerate(materials_header, start=1):
            cell = self.ws.cell(row=materials_row, column=i)
            cell.value = header
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="DDDDDD", end_color="DDDDDD", fill_type="solid")
        
        materials_data = [
            ["Рамы", calculation_result['frame_profile']['Профиль'], calculation_result['frames_count'], "Несущие стойки"],
            ["Полки", calculation_result['beam_profile']['Профиль'], calculation_result['beams_count'], "Несущие полки"],
            ["Перемычки", calculation_result['crossbar_profile']['Профиль'], calculation_result['crossbars_count'], "Соединительные элементы"],
            ["Крепеж", "Комплект метизов", calculation_result['frames_count'] // 2, "Болты, гайки, шайбы"]
        ]
        
        for i, material in enumerate(materials_data, start=materials_row + 1):
            for j, value in enumerate(material, start=1):
                self.ws.cell(row=i, column=j, value=value)
        
        # Итоги
        total_row = materials_row + len(materials_data) + 2
        self.ws[f'A{total_row}'] = "ИТОГО элементов:"
        self.ws[f'C{total_row}'] = sum([calculation_result['frames_count'], 
                                       calculation_result['beams_count'], 
                                       calculation_result['crossbars_count']])
        
        # Дата
        date_row = total_row + 1
        self.ws[f'A{date_row}'] = f"Сгенерировано: {datetime.now().strftime('%d.%m.%Y %H:%M')}"
        
        # Автоподбор ширины
        for column in self.ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = (max_length + 2)
            self.ws.column_dimensions[column_letter].width = adjusted_width
        
        filepath = f"media/generated_images/{filename}"
        self.wb.save(filepath)
        
        return filepath