"""Fixtures pytest des tests API : clients isoles, sans release reelle ni reseau."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from api_fixtures import SpyEngine, make_release_registry
from backend.app.core.config import Settings
from backend.app.main import create_app


@pytest.fixture
def spy_engine() -> SpyEngine:
    return SpyEngine()


@pytest.fixture
def release_client(spy_engine):
    app = create_app(Settings(log_level="WARNING"), registry_factory=lambda s: make_release_registry(spy_engine))
    with TestClient(app, raise_server_exceptions=False) as client:
        yield client


@pytest.fixture
def none_client():
    app = create_app(Settings(log_level="WARNING"))
    with TestClient(app, raise_server_exceptions=False) as client:
        yield client


@pytest.fixture
def mock_client():
    app = create_app(Settings(dev_mock=True, log_level="WARNING"))
    with TestClient(app, raise_server_exceptions=False) as client:
        yield client
