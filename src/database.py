"""
Database setup and session management.
Uses SQLAlchemy to connect to PostgreSQL.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.pool import NullPool
from src.config import get_settings

# Create base class for all models
Base = declarative_base()

# Get database URL from config
settings = get_settings()

# Create database engine
# NullPool: do not cache connections (good for async/scheduled tasks)
engine = create_engine(
    settings.database_url,
    poolclass=NullPool,
    echo=settings.app_debug,  # Print SQL if debug mode
)

# Create session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


def get_db():
    """
    Dependency for FastAPI: yields a database session.
    Usage:
        def my_endpoint(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Create all tables in the database.
    Run this once at startup to initialize schema.
    """
    Base.metadata.create_all(bind=engine)
