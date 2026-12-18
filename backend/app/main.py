"""FastAPI 入口。"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.api.v1 import auth, comments, admin, dramas, favorites, home, profiles

settings = get_settings()

app = FastAPI(
    title="剧浪 Julang API",
    version="2.0.0",
    description="短剧观看平台后端",
)

# CORS
origins = [o.strip() for o in settings.CORS_ORIGINS.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 路由
app.include_router(auth.router, prefix="/api/v1")
app.include_router(dramas.router, prefix="/api/v1")
app.include_router(comments.router, prefix="/api/v1")
app.include_router(favorites.router, prefix="/api/v1")
app.include_router(home.router, prefix="/api/v1")
app.include_router(profiles.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")


@app.get("/api/v1/health")
def health():
    return {"status": "ok", "version": "2.0.0"}
