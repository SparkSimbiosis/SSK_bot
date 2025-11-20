"""
API routes for calculations
"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.project import Project, ProjectStatus
from app.schemas.calculation import CalculationRequest, CalculationResponse
from app.services.rack_calculator import (
    build_row_spec,
    RowOrder,
    SectionOrder,
    format_summary,
    scale_spec,
    merge_specs,
    spec_to_dict,
)
from app.services.excel_exporter import export_spec_to_excel
from app.services.auth_service import get_or_create_default_user
import os

router = APIRouter()


@router.post("/calculate", response_model=CalculationResponse)
async def calculate_project(
    request: CalculationRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """
    Расчет проекта стеллажей.
    1. Получает проект из БД
    2. Вызывает build_row_spec из rack_calculator.py
    3. Генерирует Excel синхронно
    4. Ставит задачу на генерацию чертежа (асинхронно)
    5. Сохраняет результаты в БД
    """
    default_user = get_or_create_default_user(db)
    project = db.query(Project).filter(
        Project.id == request.project_id,
        Project.user_id == default_user.id
    ).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Конвертация row_data в RowOrder
    row_payloads = project.rows
    if not row_payloads:
        raise HTTPException(status_code=400, detail="Project has no rows configured")

    row_results = []
    scaled_specs = []
    for idx, row_payload in enumerate(row_payloads, start=1):
        sections_payload = row_payload.get("sections", [])
        if not sections_payload:
            raise HTTPException(status_code=400, detail=f"Row #{idx} has no sections")

        row_order = RowOrder(
            kind=row_payload.get("kind", "PALLET"),
            depth_mm=row_payload.get("depth_mm"),
            sections=[SectionOrder(**s) for s in sections_payload],
            upright_height=row_payload.get("upright_height", 0),
            row_quantity=row_payload.get("row_quantity", 1),
        )

        base_spec = build_row_spec(row_order)
        scaled_spec = scale_spec(base_spec, max(row_order.row_quantity, 1))
        scaled_specs.append(scaled_spec)
        row_results.append(
            {
                "index": idx,
                "kind": row_order.kind,
                "depth_mm": row_order.depth_mm,
                "upright_height": row_order.upright_height,
                "row_quantity": row_order.row_quantity,
                "sections": sections_payload,
                "specification_per_row": spec_to_dict(base_spec),
                "specification_total": spec_to_dict(scaled_spec),
                "summary": format_summary(base_spec, title=f"ряда #{idx}"),
            }
        )

    # Расчет общей спецификации проекта
    project_spec = merge_specs(scaled_specs)

    # Генерация Excel
    excel_path = f"data/temp/spec_{project.id}.xlsx"
    os.makedirs(os.path.dirname(excel_path), exist_ok=True)
    export_spec_to_excel(project_spec, excel_path)

    # Загрузка в S3 (пока просто копируем в папку для разработки)
    # TODO: реализовать upload_to_s3
    excel_url = f"/media/excel/spec_{project.id}.xlsx"
    output_path = f"data/out/spec_{project.id}.xlsx"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    import shutil
    shutil.copy(excel_path, output_path)

    # Сохранение результатов в БД
    project.status = ProjectStatus.CALCULATED
    project.calculation_result = {
        "rows": row_results,
        "totals": spec_to_dict(project_spec),
    }
    project.excel_url = excel_url
    db.commit()

    # Запуск асинхронной генерации чертежа
    # TODO: реализовать через Celery
    # background_tasks.add_task(generate_drawing_task, project.id)
    # project.status = ProjectStatus.DRAWING_GENERATING
    # db.commit()

    return CalculationResponse(
        project_id=project.id,
        specification=project.calculation_result,
        excel_url=excel_url,
        summary=format_summary(project_spec, title="проекта"),
        status="calculated"
    )

