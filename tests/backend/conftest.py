import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker
from apps.demo_crm.db import Base, build_engine, get_db
from apps.demo_crm.main import app


@pytest.fixture
def db_session(tmp_path, monkeypatch):
    monkeypatch.setenv("TEST_MODE", "1")
    engine = build_engine(f"sqlite:///{tmp_path / 'isolated.db'}")
    Base.metadata.create_all(bind=engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)
    session = factory()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture
def client(db_session):
    def override():
        yield db_session
    app.dependency_overrides[get_db] = override
    with TestClient(app) as instance:
        yield instance
    app.dependency_overrides.clear()


@pytest.fixture
def headers():
    return {"X-API-Key": "demo-local-key"}


@pytest.fixture
def payload():
    return {"full_name": "Alex Martins", "email": "alex.martins@example.test", "plan": "pro"}
