from contextlib import asynccontextmanager
import logging
from pathlib import Path

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from app.config import FRONTEND_DIR, get_settings
from app.database import engine, init_db
from app.routers import health, inquiries, newsletter

logger = logging.getLogger("uvicorn.error")
settings = get_settings()

ALLOWED_STATIC_DIRS = {"css", "fonts", "images", "js"}


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Initialize PostgreSQL tables on startup and dispose engine on shutdown."""
    try:
        await init_db()
        logger.info("Connected to PostgreSQL database 'ritesh-db' and ensured tables exist.")
    except Exception as exc:
        logger.warning(
            "Database initialization deferred (check DATABASE_URL / PostgreSQL 'ritesh-db'): %s",
            exc,
        )
    yield
    await engine.dispose()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Asynchronous FastAPI backend for LawGical Manthan Legal Consultancy backed by PostgreSQL (ritesh-db).",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Routes
app.include_router(health.router, prefix="/api")
app.include_router(inquiries.router, prefix="/api")
app.include_router(newsletter.router, prefix="/api")


if settings.serve_frontend and (FRONTEND_DIR / "index.html").exists():
    frontend_root = FRONTEND_DIR.resolve()

    @app.get("/", include_in_schema=False)
    async def serve_index():
        return FileResponse(frontend_root / "index.html")

    @app.get("/{file_path:path}", include_in_schema=False)
    async def serve_frontend_asset(file_path: str):
        clean_path = file_path.strip("/")
        if not clean_path:
            return FileResponse(frontend_root / "index.html")

        parts = Path(clean_path).parts
        if any(part.startswith(".") for part in parts):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

        target = (frontend_root / clean_path).resolve()
        if not target.is_relative_to(frontend_root) or not target.is_file():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

        # Only serve root-level .html files or files inside public asset folders
        is_root_html = len(parts) == 1 and target.suffix.lower() == ".html"
        is_public_asset = len(parts) >= 2 and parts[0] in ALLOWED_STATIC_DIRS
        if not (is_root_html or is_public_asset):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

        return FileResponse(target)
