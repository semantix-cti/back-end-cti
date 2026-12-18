from sqlalchemy import create_engine, MetaData
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings

# Força toda conexão aberta pelo pool a enxergar o schema 'cti' primeiro
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
    connect_args={"options": f"-csearch_path={settings.DB_SCHEMA},public"},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Define o schema padrão 'cti' para todos os models SQLAlchemy
metadata_obj = MetaData(schema=settings.DB_SCHEMA)
Base = declarative_base(metadata=metadata_obj)


def get_db():
    """Dependência FastAPI que abre e fecha a sessão do banco por requisição."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()