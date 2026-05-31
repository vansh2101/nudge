from abc import ABC
from sqlalchemy.orm import Session
from database.logger import logger


class DBBaseModel(ABC):
    def __init__(self, session: Session, schema_class):
        self.session = session
        self.model = schema_class
        logger.info("%s model initialized", self.model.__name__)

    def get(self, id: str):
        return self.session.get(self.model, id)

    def get_all(self):
        return self.session.query(self.model).all()

    def filter(self, **kwargs):
        return self.session.query(self.model).filter_by(**kwargs).all()

    def insert(self, **kwargs):
        obj = self.model(**kwargs)
        self.session.add(obj)
        self.session.flush()
        self.session.refresh(obj)
        logger.info("Insert operation on %s model", self.model.__name__)
        return obj

    def update(self, id: str, **kwargs):
        obj = self.session.get(self.model, id)
        if obj:
            for k, v in kwargs.items():
                setattr(obj, k, v)
            self.session.flush()
            self.session.refresh(obj)

        logger.info("%s model updated", self.model.__name__)
        return obj

    def delete(self, id: str) -> bool:
        obj = self.session.get(self.model, id)
        if obj:
            self.session.delete(obj)
            self.session.flush()
            logger.info("Delete operation on %s model", self.model.__name__)
            return True

        logger.warning(
            "Delete operation failed on %s model: object with id %s not found",
            self.model.__name__,
            id,
        )
        return False
