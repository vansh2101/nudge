import pytest
from uuid import uuid4
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database.schema import Base, TopicQueueSchema, ContractStatus
from database.models.base import DBBaseModel

NONEXISTENT_ID = str(uuid4())


@pytest.fixture
def session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()
    Base.metadata.drop_all(engine)


@pytest.fixture
def model(session):
    return DBBaseModel(session, TopicQueueSchema)


def _topic_data(**overrides):
    data = {
        "proposed_topic": "AI in healthcare",
        "evidence_summary": "Multiple studies show...",
        "sources": {"url": "https://example.com"},
    }
    data.update(overrides)
    return data


class TestInsert:
    @staticmethod
    def test_insert_returns_object(model, session):
        obj = model.insert(**_topic_data())
        session.commit()
        assert obj._id is not None

    @staticmethod
    def test_insert_persists_fields(model, session):
        obj = model.insert(**_topic_data(proposed_topic="Climate change"))
        session.commit()
        assert obj.proposed_topic == "Climate change"

    @staticmethod
    def test_insert_applies_default_status(model, session):
        obj = model.insert(**_topic_data())
        session.commit()
        assert obj.status == ContractStatus.AWAITING_REVIEW

    @staticmethod
    def test_insert_multiple_rows(model, session):
        model.insert(**_topic_data(proposed_topic="Topic A"))
        model.insert(**_topic_data(proposed_topic="Topic B"))
        session.commit()
        assert len(model.get_all()) == 2


class TestGet:
    @staticmethod
    def test_get_returns_correct_row(model, session):
        obj = model.insert(**_topic_data())
        session.commit()
        fetched = model.get(obj._id)
        assert fetched._id == obj._id

    @staticmethod
    def test_get_nonexistent_returns_none(model):
        assert model.get(NONEXISTENT_ID) is None


class TestGetAll:
    @staticmethod
    def test_get_all_empty(model):
        assert model.get_all() == []

    @staticmethod
    def test_get_all_returns_all_rows(model, session):
        model.insert(**_topic_data(proposed_topic="Topic A"))
        model.insert(**_topic_data(proposed_topic="Topic B"))
        model.insert(**_topic_data(proposed_topic="Topic C"))
        session.commit()
        assert len(model.get_all()) == 3


class TestFilter:
    @staticmethod
    def test_filter_by_status(model, session):
        model.insert(**_topic_data(proposed_topic="Topic A"))
        model.insert(
            **_topic_data(proposed_topic="Topic B", status=ContractStatus.CHOSEN)
        )
        session.commit()
        results = model.filter(status=ContractStatus.AWAITING_REVIEW)
        assert len(results) == 1
        assert results[0].proposed_topic == "Topic A"

    @staticmethod
    def test_filter_no_match_returns_empty(model, session):
        model.insert(**_topic_data())
        session.commit()
        assert model.filter(status=ContractStatus.CANCELLED) == []

    @staticmethod
    def test_filter_multiple_matches(model, session):
        model.insert(**_topic_data(proposed_topic="Topic A"))
        model.insert(**_topic_data(proposed_topic="Topic B"))
        session.commit()
        results = model.filter(status=ContractStatus.AWAITING_REVIEW)
        assert len(results) == 2


class TestUpdate:
    @staticmethod
    def test_update_modifies_field(model, session):
        obj = model.insert(**_topic_data())
        session.commit()
        updated = model.update(obj._id, proposed_topic="Updated topic")
        session.commit()
        assert updated.proposed_topic == "Updated topic"

    @staticmethod
    def test_update_nonexistent_returns_none(model):
        assert model.update(NONEXISTENT_ID, proposed_topic="X") is None

    @staticmethod
    def test_update_does_not_affect_other_rows(model, session):
        obj1 = model.insert(**_topic_data(proposed_topic="Topic A"))
        obj2 = model.insert(**_topic_data(proposed_topic="Topic B"))
        session.commit()
        model.update(obj1._id, proposed_topic="Updated A")
        session.commit()
        assert model.get(obj2._id).proposed_topic == "Topic B"


class TestDelete:
    @staticmethod
    def test_delete_removes_row(model, session):
        obj = model.insert(**_topic_data())
        session.commit()
        model.delete(obj._id)
        session.commit()
        assert model.get(obj._id) is None

    @staticmethod
    def test_delete_returns_true_on_success(model, session):
        obj = model.insert(**_topic_data())
        session.commit()
        assert model.delete(obj._id) is True

    @staticmethod
    def test_delete_returns_false_when_not_found(model):
        assert model.delete(NONEXISTENT_ID) is False

    @staticmethod
    def test_delete_does_not_affect_other_rows(model, session):
        obj1 = model.insert(**_topic_data(proposed_topic="Topic A"))
        obj2 = model.insert(**_topic_data(proposed_topic="Topic B"))
        session.commit()
        model.delete(obj1._id)
        session.commit()
        assert model.get(obj2._id) is not None
