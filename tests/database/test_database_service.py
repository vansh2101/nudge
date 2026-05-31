import pytest
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker

from database.service import DatabaseService
from database.schema import TopicQueueSchema


@pytest.fixture
def db(tmp_path):
    db_path = tmp_path / "test.db"
    service = DatabaseService.__new__(DatabaseService)
    service.engine = create_engine(f"sqlite:///{db_path}")
    service.Session = sessionmaker(bind=service.engine)
    return service


class TestCreateTables:
    @staticmethod
    def test_creates_all_tables(db):
        db.create_tables()
        tables = inspect(db.engine).get_table_names()
        assert "topic_queue" in tables
        assert "writer_tasks" in tables
        assert "post_drafts" in tables

    @staticmethod
    def test_create_tables_idempotent(db):
        db.create_tables()
        db.create_tables()  # should not raise
        assert len(inspect(db.engine).get_table_names()) == 3


class TestDropTables:
    @staticmethod
    def test_drops_all_tables(db):
        db.create_tables()
        db.drop_tables()
        assert inspect(db.engine).get_table_names() == []


class TestGetSession:
    @staticmethod
    def test_session_commits_on_success(db):
        db.create_tables()
        with db.get_session() as session:
            session.add(
                TopicQueueSchema(
                    proposed_topic="Test",
                    evidence_summary="Summary",
                    sources={},
                )
            )
        with db.get_session() as session:
            assert len(session.query(TopicQueueSchema).all()) == 1

    @staticmethod
    def test_session_rolls_back_on_exception(db):
        db.create_tables()
        with pytest.raises(ValueError):
            with db.get_session() as session:
                session.add(
                    TopicQueueSchema(
                        proposed_topic="Test",
                        evidence_summary="Summary",
                        sources={},
                    )
                )
                raise ValueError("intentional error")
        with db.get_session() as session:
            assert session.query(TopicQueueSchema).all() == []

    @staticmethod
    def test_session_closes_after_use(db):
        db.create_tables()
        with db.get_session() as session:
            captured = session
        assert not captured.in_transaction()
