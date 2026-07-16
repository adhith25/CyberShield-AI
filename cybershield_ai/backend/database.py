import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Path to the .env file in the root of cybershield_ai project
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
dotenv_path = os.path.join(BASE_DIR, ".env")

if os.path.exists(dotenv_path):
    load_dotenv(dotenv_path)
else:
    # Fallback to local .env if it exists
    load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./cybershield_ai_dev.db")
DB_PROVIDER = os.getenv("DB_PROVIDER", "sqlite")

# SQLite needs connect_args={"check_same_thread": False} to be accessed across threads
connect_args = {}
if "sqlite" in DATABASE_URL or DB_PROVIDER == "sqlite":
    connect_args = {"check_same_thread": False}

# Create engine with appropriate connect_args for development
engine = create_engine(
    DATABASE_URL, 
    connect_args=connect_args
)

# Local session factory
SessionLocal = sessionmaker(
    autocommit=False, 
    autoflush=False, 
    bind=engine
)

# Base class for SQLAlchemy models
Base = declarative_base()

# DB Dependency injection helper
def get_db():
    """
    FastAPI dependency that provides a transactional database session.
    Automatically closes the session after the request finishes.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
