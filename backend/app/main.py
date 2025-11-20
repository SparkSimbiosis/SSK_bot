"""
RackStack Backend - FastAPI Application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import users
from app.api.routes import calculations, drawings, files, projects, clients
from app.config import settings
from app.db.base import Base
from app.db.session import engine

# Создание таблиц БД
Base.metadata.create_all(bind=engine)

# Создание FastAPI приложения
app = FastAPI(
    title=settings.APP_NAME,
    description="API для проектирования стеллажных систем",
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
)

# Настройка CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключение роутов
app.include_router(
    users.router,
    prefix="/api/v1/auth",
    tags=["auth"],
)

app.include_router(
    projects.router,
    prefix="/api/v1/projects",
    tags=["projects"],
)

app.include_router(
    clients.router,
    prefix="/api/v1/clients",
    tags=["clients"],
)

app.include_router(
    calculations.router,
    prefix="/api/v1/calculations",
    tags=["calculations"],
)

app.include_router(
    drawings.router,
    prefix="/api/v1/drawings",
    tags=["drawings"],
)

app.include_router(
    files.router,
    prefix="/api/v1/files",
    tags=["files"],
)


@app.get("/")
async def root():
    """Корневой endpoint"""
    return {
        "message": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}

