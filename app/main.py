from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse
from sqlalchemy import desc, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .db import Base, get_sessionmaker
from .models import ShortURL
from .schemas import ShortenRequest, ShortenResponse, StatsResponse, SummaryResponse
from .settings import settings
from .utils import generate_code


def create_app(db_url: str | None = None, base_url: str | None = None) -> FastAPI:
    db_url = db_url or settings.db_url
    base_url = (base_url or settings.base_url).rstrip("/")

    SessionLocal, engine = get_sessionmaker(db_url)

    def get_db() -> Session:
        with SessionLocal() as session:
            yield session

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        Base.metadata.create_all(engine)
        yield

    app = FastAPI(lifespan=lifespan)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"] ,
    )

    @app.get("/")
    def index() -> FileResponse:
        return FileResponse("static/index.html")

    @app.post("/api/shorten", response_model=ShortenResponse)
    def shorten(payload: ShortenRequest, request: Request, db: Session = Depends(get_db)):
        url_str = str(payload.url)

        existing = db.scalar(select(ShortURL).where(ShortURL.original_url == url_str))
        if existing:
            return ShortenResponse(
                short_code=existing.short_code,
                short_url=f"{base_url}/{existing.short_code}",
            )

        for length in (6, 7, 8, 10):
            for _ in range(5):
                code = generate_code(length)
                row = ShortURL(original_url=url_str, short_code=code)
                db.add(row)
                try:
                    db.commit()
                except IntegrityError:
                    db.rollback()
                    continue
                return ShortenResponse(short_code=code, short_url=f"{base_url}/{code}")

        raise HTTPException(status_code=500, detail="Could not generate unique short code")

    @app.get("/api/stats/{short_code}", response_model=StatsResponse)
    def stats(short_code: str, db: Session = Depends(get_db)):
        row = db.scalar(select(ShortURL).where(ShortURL.short_code == short_code))
        if not row:
            raise HTTPException(status_code=404, detail="Short code not found")

        return StatsResponse(
            short_code=row.short_code,
            original_url=row.original_url,
            created_at=row.created_at,
            clicks=row.clicks,
        )

    @app.get("/api/summary", response_model=SummaryResponse)
    def summary(db: Session = Depends(get_db)):
        total = db.scalar(select(func.count()).select_from(ShortURL)) or 0
        recent_rows = db.scalars(select(ShortURL).order_by(desc(ShortURL.created_at)).limit(10)).all()
        recent = [
            {
                "short_code": r.short_code,
                "original_url": r.original_url,
                "short_url": f"{base_url}/{r.short_code}",
                "created_at": r.created_at,
                "clicks": r.clicks,
            }
            for r in recent_rows
        ]
        return {"total_links": total, "recent": recent}

    @app.get("/{short_code}")
    def follow(short_code: str, db: Session = Depends(get_db)):
        row = db.scalar(select(ShortURL).where(ShortURL.short_code == short_code))
        if not row:
            raise HTTPException(status_code=404, detail="Short code not found")

        row.clicks += 1
        db.add(row)
        db.commit()
        return RedirectResponse(url=row.original_url, status_code=307)

    return app


app = create_app()
