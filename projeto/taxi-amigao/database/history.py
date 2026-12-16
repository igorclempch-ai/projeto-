
"""Persistência do histórico de viagens."""

import os
from datetime import datetime, timezone

from dotenv import load_dotenv
from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Float,
    DateTime
)
from sqlalchemy.orm import declarative_base, sessionmaker

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "").strip()

# Banco local padrão caso DATABASE_URL esteja vazia.
if not DATABASE_URL:
    DATABASE_URL = "sqlite:///taxi_amigao.db"

# Compatibilidade com endereços PostgreSQL.
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgres://",
        "postgresql+psycopg://",
        1
    )

elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgresql://",
        "postgresql+psycopg://",
        1
    )

# Validação da conexão.
if not (
    DATABASE_URL.startswith("sqlite:///")
    or DATABASE_URL.startswith("postgresql+psycopg://")
):
    raise ValueError(
        "DATABASE_URL inválida. "
        "Configure SQLite ou PostgreSQL no arquivo .env."
    )

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    connect_args=(
        {"check_same_thread": False}
        if DATABASE_URL.startswith("sqlite")
        else {"connect_timeout": 10}
    )
)

SessionLocal = sessionmaker(
    bind=engine,
    expire_on_commit=False
)

Base = declarative_base()


class SearchHistory(Base):
    """Registro de uma pesquisa de viagem."""

    __tablename__ = "historico_viagens"

    id = Column(Integer, primary_key=True)

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    origin = Column(String(500), nullable=False)
    destination = Column(String(500), nullable=False)

    distance_km = Column(Float, nullable=False)
    duration_minutes = Column(Integer, nullable=False)

    taxi_count = Column(Integer, nullable=False, default=0)

    status = Column(String(50), default="consultado")


def initialize_history():
    """Cria as tabelas do banco."""

    Base.metadata.create_all(bind=engine)


def save_search(
    origin,
    destination,
    distance,
    duration,
    taxi_count
):
    """Salva uma pesquisa de viagem."""

    session = SessionLocal()

    try:
        record = SearchHistory(
            origin=origin,
            destination=destination,
            distance_km=distance,
            duration_minutes=duration,
            taxi_count=taxi_count
        )

        session.add(record)
        session.commit()

        return record.id

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()


def get_history(limit=100):
    """Consulta o histórico de viagens."""

    session = SessionLocal()

    try:
        return (
            session.query(SearchHistory)
            .order_by(SearchHistory.created_at.desc())
            .limit(limit)
            .all()
        )

    finally:
        session.close()
