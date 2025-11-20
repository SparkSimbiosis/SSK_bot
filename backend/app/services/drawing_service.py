"""
Drawing service for generating DXF, PDF, PNG files
"""
from typing import Dict, Any, List
import os
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import ezdxf
from ezdxf import units
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib import colors

# Frame and beam dimensions
FRAME_WIDTH = 50
BEAM_HEIGHT = 100
SECTION_SPACING = 100


def generate_png(row_data: Dict[str, Any], calculation_result: Dict[str, Any], output_path: str) -> str:
    """
    Генерация PNG изображения чертежа стеллажа.
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    fig, ax = plt.subplots(figsize=(14, 10))
    
    kind = row_data.get("kind", "CИ50")
    depth_mm = row_data.get("depth_mm", 600)
    sections = row_data.get("sections", [])
    
    if not sections:
        raise ValueError("No sections in row_data")
    
    # Calculate total dimensions
    total_length = sum(s["length_mm"] * s["qty"] for s in sections)
    max_levels = max(s["levels"] for s in sections)
    
    # Estimate total height (assuming ~200mm per level)
    level_height = 200
    total_height = max_levels * level_height + 300
    
    # Draw frames (vertical posts)
    frame_x = 0
    for section in sections:
        length = section["length_mm"]
        qty = section["qty"]
        for _ in range(qty):
            # Left frame
            ax.add_patch(patches.Rectangle(
                (frame_x, 0), FRAME_WIDTH, total_height,
                linewidth=2, edgecolor='#2c3e50', facecolor='#34495e', alpha=0.8
            ))
            frame_x += length
            # Right frame
            ax.add_patch(patches.Rectangle(
                (frame_x - FRAME_WIDTH, 0), FRAME_WIDTH, total_height,
                linewidth=2, edgecolor='#2c3e50', facecolor='#34495e', alpha=0.8
            ))
    
    # Draw shelves and beams
    frame_x = 0
    for section in sections:
        length = section["length_mm"]
        qty = section["qty"]
        levels = section["levels"]
        
        for _ in range(qty):
            for level in range(levels):
                y_pos = level * level_height
                
                # Beam (traverse)
                ax.add_patch(patches.Rectangle(
                    (frame_x, y_pos + level_height - BEAM_HEIGHT), 
                    length, BEAM_HEIGHT,
                    linewidth=1, edgecolor='#e74c3c', facecolor='#c0392b', alpha=0.7
                ))
                
                # Shelf (board)
                ax.add_patch(patches.Rectangle(
                    (frame_x + FRAME_WIDTH, y_pos), 
                    length - 2 * FRAME_WIDTH, level_height - BEAM_HEIGHT,
                    linewidth=1, edgecolor='#27ae60', facecolor='#2ecc71', alpha=0.5
                ))
                
                # Crossbars (if applicable)
                if calculation_result.get("crossbars"):
                    crossbar_qty = calculation_result["crossbars"].get("qty_per_shelf", 0)
                    if crossbar_qty > 2:
                        step = (length - 2 * FRAME_WIDTH - 200) / (crossbar_qty - 1)
                        for i in range(1, crossbar_qty - 1):
                            x_pos = frame_x + FRAME_WIDTH + 100 + i * step
                            ax.plot([x_pos, x_pos], [y_pos, y_pos + level_height - BEAM_HEIGHT], 
                                   'k--', linewidth=0.5, alpha=0.5)
            
            frame_x += length
    
    # Add labels and title
    ax.set_xlim(-100, total_length + 100)
    ax.set_ylim(-100, total_height + 500)
    ax.set_aspect('equal')
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.set_xlabel('Длина, мм', fontsize=12)
    ax.set_ylabel('Высота, мм', fontsize=12)
    
    title = f"Стеллаж {kind} - Глубина: {depth_mm} мм"
    ax.set_title(title, fontsize=14, pad=20, fontweight='bold')
    
    # Add specification text
    spec_text = f"Рам: {calculation_result.get('frames_qty', 0)} шт\n"
    spec_text += f"Полок: {calculation_result.get('shelves_qty', 0)} шт\n"
    spec_text += f"Площадь: {calculation_result.get('area_m2', 0)} м²"
    
    ax.text(total_length + 150, total_height / 2, spec_text,
            fontsize=10, va='center', 
            bbox=dict(boxstyle="round,pad=0.5", facecolor="lightblue", alpha=0.8))
    
    # Add legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor='#34495e', alpha=0.8, label='Рама'),
        Patch(facecolor='#c0392b', alpha=0.7, label='Траверса'),
        Patch(facecolor='#2ecc71', alpha=0.5, label='Полка'),
    ]
    ax.legend(handles=legend_elements, loc='upper right')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    
    return output_path


def generate_dxf(row_data: Dict[str, Any], calculation_result: Dict[str, Any], output_path: str) -> str:
    """
    Генерация DXF чертежа стеллажа.
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Create a new DXF document
    doc = ezdxf.new('R2010')
    doc.units = units.MM
    msp = doc.modelspace()
    
    kind = row_data.get("kind", "CИ50")
    depth_mm = row_data.get("depth_mm", 600)
    sections = row_data.get("sections", [])
    
    if not sections:
        raise ValueError("No sections in row_data")
    
    # Calculate dimensions
    total_length = sum(s["length_mm"] * s["qty"] for s in sections)
    max_levels = max(s["levels"] for s in sections)
    level_height = 200
    total_height = max_levels * level_height + 300
    
    # Draw frames (vertical posts)
    frame_x = 0
    for section in sections:
        length = section["length_mm"]
        qty = section["qty"]
        for _ in range(qty):
            # Left frame
            msp.add_lwpolyline([
                (frame_x, 0),
                (frame_x + FRAME_WIDTH, 0),
                (frame_x + FRAME_WIDTH, total_height),
                (frame_x, total_height),
                (frame_x, 0)
            ], close=True)
            
            frame_x += length
            
            # Right frame
            msp.add_lwpolyline([
                (frame_x - FRAME_WIDTH, 0),
                (frame_x, 0),
                (frame_x, total_height),
                (frame_x - FRAME_WIDTH, total_height),
                (frame_x - FRAME_WIDTH, 0)
            ], close=True)
    
    # Draw shelves and beams
    frame_x = 0
    for section in sections:
        length = section["length_mm"]
        qty = section["qty"]
        levels = section["levels"]
        
        for _ in range(qty):
            for level in range(levels):
                y_pos = level * level_height
                
                # Beam (traverse)
                msp.add_lwpolyline([
                    (frame_x, y_pos + level_height - BEAM_HEIGHT),
                    (frame_x + length, y_pos + level_height - BEAM_HEIGHT),
                    (frame_x + length, y_pos + level_height),
                    (frame_x, y_pos + level_height),
                    (frame_x, y_pos + level_height - BEAM_HEIGHT)
                ], close=True)
                
                # Shelf (board)
                msp.add_lwpolyline([
                    (frame_x + FRAME_WIDTH, y_pos),
                    (frame_x + length - FRAME_WIDTH, y_pos),
                    (frame_x + length - FRAME_WIDTH, y_pos + level_height - BEAM_HEIGHT),
                    (frame_x + FRAME_WIDTH, y_pos + level_height - BEAM_HEIGHT),
                    (frame_x + FRAME_WIDTH, y_pos)
                ], close=True)
                
                # Crossbars
                if calculation_result.get("crossbars"):
                    crossbar_qty = calculation_result["crossbars"].get("qty_per_shelf", 0)
                    if crossbar_qty > 2:
                        step = (length - 2 * FRAME_WIDTH - 200) / (crossbar_qty - 1)
                        for i in range(1, crossbar_qty - 1):
                            x_pos = frame_x + FRAME_WIDTH + 100 + i * step
                            msp.add_line(
                                (x_pos, y_pos),
                                (x_pos, y_pos + level_height - BEAM_HEIGHT)
                            )
            
            frame_x += length
    
    # Add text annotation
    msp.add_text(
        f"Стеллаж {kind} - Глубина: {depth_mm} мм",
        dxfattribs={'height': 50, 'style': 'Standard'}
    ).set_placement((total_length / 2, total_height + 200))
    
    # Add dimensions
    # Left dimension
    msp.add_line((0, -100), (0, 0))
    msp.add_line((total_length, -100), (total_length, 0))
    msp.add_line((0, -100), (total_length, -100))
    msp.add_text(
        f"{total_length} мм",
        dxfattribs={'height': 30}
    ).set_placement((total_length / 2, -150))
    
    # Height dimension
    msp.add_line((-100, 0), (0, 0))
    msp.add_line((-100, total_height), (0, total_height))
    msp.add_line((-100, 0), (-100, total_height))
    msp.add_text(
        f"{total_height} мм",
        dxfattribs={'height': 30, 'rotation': 90}
    ).set_placement((-150, total_height / 2))
    
    # Save DXF file
    doc.saveas(output_path)
    
    return output_path


def generate_pdf(row_data: Dict[str, Any], calculation_result: Dict[str, Any], output_path: str) -> str:
    """
    Генерация PDF чертежа стеллажа.
    Использует matplotlib для создания изображения, затем конвертирует в PDF.
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Create temporary PNG first
    temp_png = output_path.replace('.pdf', '_temp.png')
    generate_png(row_data, calculation_result, temp_png)
    
    # Convert PNG to PDF using reportlab
    from PIL import Image
    
    img = Image.open(temp_png)
    img_width, img_height = img.size
    
    # Create PDF with appropriate size
    pdf_width = img_width * 0.264583  # Convert pixels to mm
    pdf_height = img_height * 0.264583
    
    c = canvas.Canvas(output_path, pagesize=(pdf_width * mm, pdf_height * mm))
    
    # Draw image
    c.drawImage(temp_png, 0, 0, width=pdf_width * mm, height=pdf_height * mm)
    
    # Add title
    c.setFont("Helvetica-Bold", 16)
    kind = row_data.get("kind", "CИ50")
    depth_mm = row_data.get("depth_mm", 600)
    c.drawString(10 * mm, (pdf_height - 20) * mm, f"Стеллаж {kind} - Глубина: {depth_mm} мм")
    
    # Add specification
    c.setFont("Helvetica", 10)
    y_pos = (pdf_height - 40) * mm
    c.drawString(10 * mm, y_pos, f"Рам: {calculation_result.get('frames_qty', 0)} шт")
    y_pos -= 15
    c.drawString(10 * mm, y_pos, f"Полок: {calculation_result.get('shelves_qty', 0)} шт")
    y_pos -= 15
    c.drawString(10 * mm, y_pos, f"Площадь: {calculation_result.get('area_m2', 0)} м²")
    
    c.save()
    
    # Clean up temporary PNG
    if os.path.exists(temp_png):
        os.remove(temp_png)
    
    return output_path
