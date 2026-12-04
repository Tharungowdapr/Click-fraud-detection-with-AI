"""In-product guide APIs: feature catalogue and measured evaluation summary."""
from __future__ import annotations

import os

from fastapi.testclient import TestClient

from aegis.api.app import create_app
from aegis.streaming.features import FEATURES


def _login(client: TestClient, who: str = "viewer") -> dict:
    r = client.post("/api/auth/login", json={"email": f"{who}@aegis.local",
                                             "password": os.environ[f"{who.upper()}_PASSWORD"]})
    assert r.status_code == 200, r.text
    return {"Authorization": "Bearer " + r.json()["token"]}


def test_feature_catalogue_covers_every_model_feature(settings, bundle):
    with TestClient(create_app(settings, bundle=bundle)) as c:
        h = _login(c)
        r = c.get("/api/features", headers=h)
        assert r.status_code == 200
        rows = r.json()["features"]
        assert {row["name"] for row in rows} == set(FEATURES)
        assert all(row["label"] and row["description"] and row["group"] for row in rows)
        assert [row["label"].lower() for row in rows] == sorted(row["label"].lower() for row in rows)


def test_evaluation_summary_is_measured_or_explicitly_unavailable(settings, bundle):
    with TestClient(create_app(settings, bundle=bundle)) as c:
        h = _login(c)
        r = c.get("/api/evaluation/summary", headers=h)
        assert r.status_code == 200
        body = r.json()
        assert "available" in body and "metrics" in body and "benchmark" in body
        if body["available"]:
            assert body["metrics"]["ensemble"]["pr_auc"] is not None
            assert body["metrics"]["system"]["flag_precision"] is not None
        else:
            assert body["metrics"] is None


def test_guide_apis_require_a_session(settings, bundle):
    with TestClient(create_app(settings, bundle=bundle)) as c:
        assert c.get("/api/features").status_code == 401
        assert c.get("/api/evaluation/summary").status_code == 401
