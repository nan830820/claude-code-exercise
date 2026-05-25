import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from models.base import Base
import models  # noqa: F401 — registers all mappers


@pytest.fixture
def session() -> Session:
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    s = SessionLocal()
    try:
        yield s
        s.commit()
    except Exception:
        s.rollback()
        raise
    finally:
        s.close()
    Base.metadata.drop_all(engine)
