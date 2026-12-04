"""Credential bootstrapping must never fall back to a published demo password."""
from __future__ import annotations

import logging
import re

import pytest
from fastapi.testclient import TestClient

from aegis.api.app import create_app
from aegis.config import load_settings
from aegis.security.auth import verify_password

PASSWORD_ENVS = ("ADMIN_PASSWORD", "ANALYST_PASSWORD", "VIEWER_PASSWORD")
STRONG = {
    "ADMIN_PASSWORD": "prod-admin-pw-7c1e94b6a2d8f0",
    "ANALYST_PASSWORD": "prod-analyst-pw-3a8d51e7b9c2f4",
    "VIEWER_PASSWORD": "prod-viewer-pw-6f2b83d5a1e9c7",
}
SECRET = "unit-test-jwt-secret-0123456789abcdef"
MASTER = "unit-test-master-key-fedcba9876543210"


def _settings(tmp_path, env: str = "production"):
    s = load_settings()
    s.set("app.env", env)
    s.set("app.db_path", str(tmp_path / "credentials.db"))
    s.set("app.models_dir", str(tmp_path / "models"))
    s.set("agent.enabled", False)
    return s


def _production_env(monkeypatch) -> None:
    monkeypatch.setenv("SECRET_KEY", SECRET)
    monkeypatch.setenv("MASTER_KEY", MASTER)
    for key, value in STRONG.items():
        monkeypatch.setenv(key, value)


def _login(client: TestClient, email: str, password: str):
    return client.post("/api/auth/login", json={"email": email, "password": password})


@pytest.mark.parametrize("missing", PASSWORD_ENVS)
def test_production_requires_every_seeded_password(monkeypatch, tmp_path, missing):
    _production_env(monkeypatch)
    monkeypatch.delenv(missing)
    with pytest.raises(RuntimeError, match=missing):
        create_app(_settings(tmp_path), bundle=None)


def test_production_rejects_the_old_demo_default(monkeypatch, tmp_path):
    _production_env(monkeypatch)
    app = create_app(_settings(tmp_path), bundle=None)
    with TestClient(app) as client:
        # Negative test: the previously published defaults must not authenticate anywhere.
        assert _login(client, "admin@aegis.local", "admin123").status_code == 401
        assert _login(client, "analyst@aegis.local", "analyst123").status_code == 401
        assert _login(client, "viewer@aegis.local", "viewer123").status_code == 401
        assert _login(client, "admin@aegis.local", STRONG["ADMIN_PASSWORD"]).status_code == 200


def test_development_first_boot_generates_logs_and_hashes_password(monkeypatch, tmp_path, caplog):
    apparatus = _settings(tmp_path, env="development")
    for key in PASSWORD_ENVS:
        monkeypatch.delenv(key, raising=False)

    with caplog.at_level(logging.WARNING, logger="aegis"):
        app = create_app(apparatus, bundle=None)

    match = re.search(r"Generated first-boot password for admin@aegis\.local: (\S+)", caplog.text)
    assert match, "first-boot password was not logged"
    generated = match.group(1)
    assert len(generated) >= 16

    row = app.state.store.get_user("admin@aegis.local")
    assert row is not None
    assert row["password_hash"] != generated
    assert verify_password(generated, row["password_hash"])
    assert "Generated first-boot password" in caplog.text

    with TestClient(app) as client:
        assert _login(client, "admin@aegis.local", "admin123").status_code == 401
        assert _login(client, "admin@aegis.local", generated).status_code == 200

    # A restart with an existing user must not print (or rotate) the password again.
    caplog.clear()
    with caplog.at_level(logging.WARNING, logger="aegis"):
        create_app(apparatus, bundle=None)
    assert "Generated first-boot password" not in caplog.text
