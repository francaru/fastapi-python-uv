import asyncio
import os
from typing import Any, Generator

import pytest
from fastapi.testclient import TestClient

from alembic import command
from alembic.config import Config
from app.api.main import app


@pytest.fixture(scope="session", autouse=True)
def windows_event_loop_policy() -> None:
    if os.name == "nt":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())


@pytest.fixture(scope="session")
def project_directory() -> str:
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(scope="session", autouse=True)
def migrate_database(project_directory: str) -> None:
    config = Config(os.path.join(project_directory, "alembic.ini"))
    command.upgrade(config, "head")


@pytest.fixture(scope="session")
def client() -> Generator[TestClient, Any, None]:
    # Keep one TestClient (and underlying ASGI lifespan/event loop context)
    # for the full test session to avoid cross-loop asyncpg futures on Windows.
    with TestClient(app) as test_client:
        yield test_client
