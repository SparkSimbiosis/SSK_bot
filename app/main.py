from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.firebase import init_firebase
from app.routers import client, project, rack, rows

API_PREFIX = "/api/v1"


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Ensure Firebase is initialised before serving requests.
    init_firebase()
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="Rack System CRM API",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(client.router, prefix=API_PREFIX)
    app.include_router(project.router, prefix=API_PREFIX)
    app.include_router(rows.router, prefix=API_PREFIX)
    app.include_router(rack.router, prefix=API_PREFIX)

    return app


app = create_app()

