"""
Celery tasks for async drawing generation
"""
from celery import Task
from sqlalchemy.orm import Session
from app.core.celery_app import celery_app
from app.db.session import SessionLocal
from app.models.project import Project, ProjectStatus
from app.services.drawing_service import generate_dxf, generate_pdf, generate_png
from app.services.storage import upload_to_s3
from app.config import settings
import os


def get_db() -> Session:
    """Get database session for Celery tasks"""
    db = SessionLocal()
    try:
        return db
    finally:
        pass  # Don't close here, let the task handle it


@celery_app.task(bind=True, name="app.tasks.drawing_tasks.generate_dxf_task")
def generate_dxf_task(self: Task, project_id: int) -> dict:
    """Генерация DXF чертежа для проекта"""
    db = SessionLocal()
    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            return {"error": "Project not found", "project_id": project_id}
        
        if not project.row_data or not project.calculation_result:
            return {"error": "Project data or calculation result not found", "project_id": project_id}
        
        # Update status
        project.status = ProjectStatus.DRAWING_GENERATING
        db.commit()
        
        # Generate DXF
        dxf_path = os.path.join(settings.OUTPUT_DIR, f"drawing_{project_id}.dxf")
        os.makedirs(os.path.dirname(dxf_path), exist_ok=True)
        
        generate_dxf(project.row_data, project.calculation_result, dxf_path)
        
        # Upload to storage
        s3_key = f"projects/{project_id}/drawing.dxf"
        dxf_url = upload_to_s3(dxf_path, s3_key)
        
        # Update project
        project.dxf_url = dxf_url
        project.status = ProjectStatus.COMPLETED
        db.commit()
        
        return {"dxf_url": dxf_url, "project_id": project_id, "status": "completed"}
        
    except Exception as e:
        # Update project status to error
        try:
            project = db.query(Project).filter(Project.id == project_id).first()
            if project:
                project.status = ProjectStatus.ERROR
                db.commit()
        except:
            pass
        
        return {"error": str(e), "project_id": project_id, "status": "error"}
    finally:
        db.close()


@celery_app.task(bind=True, name="app.tasks.drawing_tasks.generate_pdf_task")
def generate_pdf_task(self: Task, project_id: int) -> dict:
    """Генерация PDF чертежа для проекта"""
    db = SessionLocal()
    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            return {"error": "Project not found", "project_id": project_id}
        
        if not project.row_data or not project.calculation_result:
            return {"error": "Project data or calculation result not found", "project_id": project_id}
        
        # Generate PDF
        pdf_path = os.path.join(settings.OUTPUT_DIR, f"drawing_{project_id}.pdf")
        os.makedirs(os.path.dirname(pdf_path), exist_ok=True)
        
        generate_pdf(project.row_data, project.calculation_result, pdf_path)
        
        # Upload to storage
        s3_key = f"projects/{project_id}/drawing.pdf"
        pdf_url = upload_to_s3(pdf_path, s3_key)
        
        # Update project
        project.pdf_url = pdf_url
        db.commit()
        
        return {"pdf_url": pdf_url, "project_id": project_id, "status": "completed"}
        
    except Exception as e:
        return {"error": str(e), "project_id": project_id, "status": "error"}
    finally:
        db.close()


@celery_app.task(bind=True, name="app.tasks.drawing_tasks.generate_png_task")
def generate_png_task(self: Task, project_id: int) -> dict:
    """Генерация PNG изображения для проекта"""
    db = SessionLocal()
    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            return {"error": "Project not found", "project_id": project_id}
        
        if not project.row_data or not project.calculation_result:
            return {"error": "Project data or calculation result not found", "project_id": project_id}
        
        # Generate PNG
        png_path = os.path.join(settings.MEDIA_DIR, f"drawing_{project_id}.png")
        os.makedirs(os.path.dirname(png_path), exist_ok=True)
        
        generate_png(project.row_data, project.calculation_result, png_path)
        
        # Upload to storage
        s3_key = f"projects/{project_id}/drawing.png"
        png_url = upload_to_s3(png_path, s3_key)
        
        # Update project
        project.png_url = png_url
        db.commit()
        
        return {"png_url": png_url, "project_id": project_id, "status": "completed"}
        
    except Exception as e:
        return {"error": str(e), "project_id": project_id, "status": "error"}
    finally:
        db.close()


@celery_app.task(bind=True, name="app.tasks.drawing_tasks.generate_all_drawings_task")
def generate_all_drawings_task(self: Task, project_id: int) -> dict:
    """Генерация всех форматов чертежей для проекта"""
    db = SessionLocal()
    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            return {"error": "Project not found", "project_id": project_id}
        
        if not project.row_data or not project.calculation_result:
            return {"error": "Project data or calculation result not found", "project_id": project_id}
        
        # Update status
        project.status = ProjectStatus.DRAWING_GENERATING
        db.commit()
        
        results = {}
        
        # Generate DXF
        try:
            dxf_path = os.path.join(settings.OUTPUT_DIR, f"drawing_{project_id}.dxf")
            os.makedirs(os.path.dirname(dxf_path), exist_ok=True)
            generate_dxf(project.row_data, project.calculation_result, dxf_path)
            s3_key = f"projects/{project_id}/drawing.dxf"
            dxf_url = upload_to_s3(dxf_path, s3_key)
            project.dxf_url = dxf_url
            results["dxf_url"] = dxf_url
        except Exception as e:
            results["dxf_error"] = str(e)
        
        # Generate PDF
        try:
            pdf_path = os.path.join(settings.OUTPUT_DIR, f"drawing_{project_id}.pdf")
            os.makedirs(os.path.dirname(pdf_path), exist_ok=True)
            generate_pdf(project.row_data, project.calculation_result, pdf_path)
            s3_key = f"projects/{project_id}/drawing.pdf"
            pdf_url = upload_to_s3(pdf_path, s3_key)
            project.pdf_url = pdf_url
            results["pdf_url"] = pdf_url
        except Exception as e:
            results["pdf_error"] = str(e)
        
        # Generate PNG
        try:
            png_path = os.path.join(settings.MEDIA_DIR, f"drawing_{project_id}.png")
            os.makedirs(os.path.dirname(png_path), exist_ok=True)
            generate_png(project.row_data, project.calculation_result, png_path)
            s3_key = f"projects/{project_id}/drawing.png"
            png_url = upload_to_s3(png_path, s3_key)
            project.png_url = png_url
            results["png_url"] = png_url
        except Exception as e:
            results["png_error"] = str(e)
        
        # Update project status
        project.status = ProjectStatus.COMPLETED
        db.commit()
        
        results["project_id"] = project_id
        results["status"] = "completed"
        
        return results
        
    except Exception as e:
        # Update project status to error
        try:
            project = db.query(Project).filter(Project.id == project_id).first()
            if project:
                project.status = ProjectStatus.ERROR
                db.commit()
        except:
            pass
        
        return {"error": str(e), "project_id": project_id, "status": "error"}
    finally:
        db.close()
