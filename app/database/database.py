from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from app.core.config import get_settings

s = get_settings()
args = {"check_same_thread": False} if s.database_url.startswith("sqlite") else {}
engine = create_engine(s.database_url, connect_args=args, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)

class Base(DeclarativeBase): pass

def init_db():
    from app.database import models
    Base.metadata.create_all(bind=engine)
