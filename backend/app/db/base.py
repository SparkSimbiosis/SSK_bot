"""
Base database configuration
"""
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

# Импортируем все модели, чтобы Alembic мог их обнаружить
from app.models import user, client, project, profile  # noqa

