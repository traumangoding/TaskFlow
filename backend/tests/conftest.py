"""Uji memakai SQLite sementara, atau MySQL bila TEST_DATABASE_URL diisi.

    python -m pytest backend/tests -q
    TEST_DATABASE_URL=mysql+pymysql://taskflow:sandi@localhost/taskflow_test python -m pytest backend/tests -q
"""
import os
import tempfile
import uuid

import pytest

os.environ["DATABASE_URL"] = os.environ.get(
    "TEST_DATABASE_URL", "sqlite:///" + os.path.join(tempfile.mkdtemp(), "uji.db"))

from fastapi.testclient import TestClient  # noqa: E402

from backend.db import Base, engine  # noqa: E402
from backend.main import app  # noqa: E402


@pytest.fixture
def client():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with TestClient(app) as c:
        c.headers["X-Session-Id"] = str(uuid.uuid4())
        yield c
