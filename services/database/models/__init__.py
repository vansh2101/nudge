from database.schema import Base
from database.models.base import DBBaseModel
from database.models.topic_queue import TopicQueue


__all__ = ["DBBaseModel", "TopicQueue"]

for _mapper in Base.registry.mappers:
    _name = _mapper.class_.__name__
    if _name not in globals():
        _cls = type(
            _name,
            (DBBaseModel,),
            {
                "__init__": lambda self, session, sc=_mapper.class_: (
                    DBBaseModel.__init__(self, session, sc)
                )
            },
        )
        globals()[_name] = _cls
        __all__.append(_name)
