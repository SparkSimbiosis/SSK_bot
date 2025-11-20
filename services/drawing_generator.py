import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
import numpy as np
import os
from utils.helpers import calculate_aspect_ratio

class DrawingGenerator:
    def __init__(self):
        self.fig = None
        self.ax = None
        
    def generate_pallet_rack_drawing(self, params, calculation_result, save_path="media/generated_images/rack_drawing.png"):
        """Генерация чертежа паллетного стеллажа"""
        plt.style.use('default')
        self.fig, self.ax = plt.subplots(figsize=(12, 8))
        
        # Параметры стеллажа
        rows = params['rows']
        levels = params['levels']
        pallet_width = 1200  # стандартная ширина паллеты
        pallet_depth = next(p["depth"] for p in PALLET_TYPES.values() if p["name"] == params['pallet_type'])
        pallet_height = params['pallet_height']
        
        # Размеры элементов
        frame_width = 50
        beam_height = 100
        corridor_width = params.get('corridor_width', 2500)
        
        # Расчет общих размеров
        total_width = rows * pallet_depth + (rows - 1) * corridor_width
        total_height = levels * (pallet_height + beam_height) + 500
        
        # Отрисовка рам
        for row in range(rows):
            x_pos = row * (pallet_depth + corridor_width)
            # Левая рама
            self.ax.add_patch(patches.Rectangle(
                (x_pos, 0), frame_width, total_height,
                linewidth=2, edgecolor='#2c3e50', facecolor='#34495e', alpha=0.8
            ))
            # Правая рама
            self.ax.add_patch(patches.Rectangle(
                (x_pos + pallet_depth - frame_width, 0), frame_width, total_height,
                linewidth=2, edgecolor='#2c3e50', facecolor='#34495e', alpha=0.8
            ))
        
        # Отрисовка траверс и паллет
        for row in range(rows):
            for level in range(levels):
                y_pos = level * (pallet_height + beam_height)
                x_pos = row * (pallet_depth + corridor_width)
                
                # Траверса
                self.ax.add_patch(patches.Rectangle(
                    (x_pos, y_pos + pallet_height), pallet_depth, beam_height,
                    linewidth=1, edgecolor='#e74c3c', facecolor='#c0392b', alpha=0.7
                ))
                
                # Паллета
                self.ax.add_patch(patches.Rectangle(
                    (x_pos, y_pos), pallet_depth, pallet_height,
                    linewidth=1, edgecolor='#27ae60', facecolor='#2ecc71', alpha=0.6
                ))
        
        # Отрисовка проездов
        for row in range(rows - 1):
            x_pos = (row + 1) * pallet_depth + row * corridor_width
            self.ax.add_patch(patches.Rectangle(
                (x_pos, 0), corridor_width, total_height,
                linewidth=1, edgecolor='#f39c12', facecolor='#f1c40f', alpha=0.2
            ))
            self.ax.text(x_pos + corridor_width/2, total_height + 200, 
                        f'Проезд\n{corridor_width}мм', 
                        ha='center', va='bottom', fontsize=10, color='#e67e22')
        
        # Настройка графика
        self.ax.set_xlim(-500, total_width + 500)
        self.ax.set_ylim(-500, total_height + 1000)
        self.ax.set_aspect('equal')
        self.ax.grid(True, alpha=0.3)
        self.ax.set_xlabel('Ширина, мм')
        self.ax.set_ylabel('Высота, мм')
        
        # Заголовок с параметрами
        title_text = (
            f"Паллетный стеллаж - {params['pallet_type']}\n"
            f"Ряды: {rows}, Ярусы: {levels}, "
            f"Вместимость: {calculation_result['total_capacity']} паллет"
        )
        self.ax.set_title(title_text, fontsize=14, pad=20)
        
        # Легенда профилей
        legend_text = (
            f"Профили:\n"
            f"• {calculation_result['frame_profile']['Профиль']}\n"
            f"• {calculation_result['beam_profile']['Профиль']}\n"
            f"• {calculation_result['crossbar_profile']['Профиль']}"
        )
        self.ax.text(total_width + 300, total_height/2, legend_text, 
                    fontsize=10, va='center', bbox=dict(boxstyle="round,pad=0.3", facecolor="lightblue"))
        
        # Создание папки если не существует
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.tight_layout()
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        return save_path
    
    def generate_shelf_rack_drawing(self, params, calculation_result, save_path="media/generated_images/shelf_drawing.png"):
        """Генерация чертежа полочного стеллажа"""
        plt.style.use('default')
        self.fig, self.ax = plt.subplots(figsize=(12, 8))
        
        # Параметры стеллажа
        sections = params['sections']
        levels = params['levels']
        shelf_width = params['shelf_width']
        shelf_depth = params['shelf_depth']
        shelf_height = params['shelf_height']
        
        # Размеры элементов
        frame_width = 40
        beam_height = 30
        section_spacing = 100
        
        # Расчет общих размеров
        total_width = sections * (shelf_width + frame_width * 2) + (sections - 1) * section_spacing
        total_height = levels * (shelf_height + beam_height) + 300
        
        # Отрисовка секций
        for section in range(sections):
            x_pos = section * (shelf_width + frame_width * 2 + section_spacing)
            
            # Рамы
            self.ax.add_patch(patches.Rectangle(
                (x_pos, 0), frame_width, total_height,
                linewidth=2, edgecolor='#2c3e50', facecolor='#34495e', alpha=0.8
            ))
            self.ax.add_patch(patches.Rectangle(
                (x_pos + shelf_width + frame_width, 0), frame_width, total_height,
                linewidth=2, edgecolor='#2c3e50', facecolor='#34495e', alpha=0.8
            ))
            
            # Полки
            for level in range(levels):
                y_pos = level * (shelf_height + beam_height)
                
                # Траверса (опора полки)
                self.ax.add_patch(patches.Rectangle(
                    (x_pos, y_pos + shelf_height), shelf_width + frame_width * 2, beam_height,
                    linewidth=1, edgecolor='#e74c3c', facecolor='#c0392b', alpha=0.7
                ))
                
                # Полка
                self.ax.add_patch(patches.Rectangle(
                    (x_pos + frame_width, y_pos), shelf_width, shelf_height,
                    linewidth=1, edgecolor='#27ae60', facecolor='#2ecc71', alpha=0.5
                ))
        
        # Настройка графика
        self.ax.set_xlim(-100, total_width + 100)
        self.ax.set_ylim(-100, total_height + 300)
        self.ax.set_aspect('equal')
        self.ax.grid(True, alpha=0.3)
        self.ax.set_xlabel('Ширина, мм')
        self.ax.set_ylabel('Высота, мм')
        
        # Заголовок
        title_text = (
            f"Полочный стеллаж\n"
            f"Секции: {sections}, Ярусы: {levels}, "
            f"Полок: {calculation_result['total_shelves']}"
        )
        self.ax.set_title(title_text, fontsize=14, pad=20)
        
        # Легенда
        legend_text = (
            f"Профили:\n"
            f"• {calculation_result['frame_profile']['Профиль']}\n"
            f"• {calculation_result['beam_profile']['Профиль']}"
        )
        self.ax.text(total_width + 150, total_height/2, legend_text, 
                    fontsize=10, va='center', bbox=dict(boxstyle="round,pad=0.3", facecolor="lightblue"))
        
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.tight_layout()
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        return save_path