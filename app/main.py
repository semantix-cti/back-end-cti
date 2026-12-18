from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.core.config import settings
from app.core.database import get_db

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["Health"])
def health_check(db: Session = Depends(get_db)):
    try:
        result = db.execute(
            text(
                """
                SELECT current_database() AS db,
                       current_user AS user,
                       current_schema() AS schema,
                       (SELECT count(*) FROM cti.daily_security) AS total_dailys
                """
            )
        ).mappings().first()

        return {
            "status": "ok",
            "database": result["db"],
            "user": result["user"],
            "active_schema": result["schema"],
            "total_dailys_in_db": result["total_dailys"],
        }
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Erro de conexão com PostgreSQL: {exc}")