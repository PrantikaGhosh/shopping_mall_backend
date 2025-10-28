import logging
from urllib.parse import quote_plus

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base

from app.core import config

logger = logging.getLogger(__name__)

# URL for connecting *to the server* (no specific DB)
_password = quote_plus(config.MYSQL_PASSWORD)
SERVER_URL = (
    f"mysql+mysqlconnector://{config.MYSQL_USER}:"
    f"{_password}@{config.MYSQL_HOST}:"
    f"{config.MYSQL_PORT}/"
)

# URL for your actual application DB
DATABASE_URL = (
    f"mysql+mysqlconnector://{config.MYSQL_USER}:"
    f"{_password}@{config.MYSQL_HOST}:"
    f"{config.MYSQL_PORT}/{config.MYSQL_DB}"
)

# Engines
server_engine = create_engine(SERVER_URL)
engine        = create_engine(DATABASE_URL)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for your models
Base = declarative_base()

def init_db():
    """
    1. Connect to MySQL server (no DB) and log connection status.
    2. CREATE DATABASE IF NOT EXISTS <DB_NAME>
    """
    try:
        with server_engine.connect() as conn:
            logger.info("✅ Connected to MySQL server successfully")
            conn.execute(text(f"CREATE DATABASE IF NOT EXISTS `{config.MYSQL_DB}`"))
            logger.info(f"✅ Database `{config.MYSQL_DB}` is ready")
    except Exception as e:
        logger.error(f"❌ Could not connect to MySQL or create database: {e}")
        raise
