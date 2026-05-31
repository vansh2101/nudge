from sqlalchemy.orm import Session
from database.models import DBBaseModel
from database.schema import TopicQueueSchema


class TopicQueue(DBBaseModel):
    def __init__(self, session: Session):
        super().__init__(session, TopicQueueSchema)
