from contextlib import contextmanager
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database.schema import Base
from database.logger import logger

from config.constants import DATABASE_PATH


class DatabaseService:
    def __init__(self):
        DB_URL = f"sqlite:////{DATABASE_PATH}"
        self.engine = create_engine(DB_URL, echo=True)
        self.Session = sessionmaker(bind=self.engine)

        logger.info("Database initialized")

    @contextmanager
    def get_session(self):
        session = self.Session()
        try:
            yield session
            session.commit()
            logger.info("Database session committed")
        except Exception as e:
            session.rollback()
            logger.error("Database session rolled back due to error: %s", e)
            raise
        finally:
            session.close()
            logger.debug("Database session closed")

    def create_tables(self):
        Base.metadata.create_all(bind=self.engine)
        logger.info("Database tables created")

    def drop_tables(self):
        Base.metadata.drop_all(bind=self.engine)
        logger.info("Database tables dropped")
