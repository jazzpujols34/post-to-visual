"""Offline tests for provider selection and client construction in gen_illustrations.py.

Run with a Python that has google-genai installed:
  python -m pytest -q scripts/tests
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import gen_illustrations as gi  # noqa: E402

PROVIDER_VARS = ("P2V_PROVIDER", "GEMINI_API_KEY", "GOOGLE_CLOUD_PROJECT",
                 "GOOGLE_CLOUD_LOCATION", "P2V_GCLOUD_ACCOUNT")


@pytest.fixture(autouse=True)
def clean_env(monkeypatch, tmp_path):
    for var in PROVIDER_VARS:
        monkeypatch.delenv(var, raising=False)
    # keep .env discovery away from the real machine
    monkeypatch.setattr(gi, "env_candidates", lambda spec_path: [])
    monkeypatch.chdir(tmp_path)


class FakeClient:
    def __init__(self, **kwargs):
        self.kwargs = kwargs


@pytest.fixture
def fake_client(monkeypatch):
    monkeypatch.setattr(gi.genai, "Client", FakeClient)


SPEC = Path("spec.json")


# --- provider resolution: CLI > spec > P2V_PROVIDER env > gemini ---

def test_provider_defaults_to_gemini():
    assert gi.resolve_provider(None, {}) == "gemini"


def test_provider_env_beats_default(monkeypatch):
    monkeypatch.setenv("P2V_PROVIDER", "vertex")
    assert gi.resolve_provider(None, {}) == "vertex"


def test_provider_spec_beats_env(monkeypatch):
    monkeypatch.setenv("P2V_PROVIDER", "vertex")
    assert gi.resolve_provider(None, {"provider": "gemini"}) == "gemini"


def test_provider_cli_beats_spec():
    assert gi.resolve_provider("Vertex", {"provider": "gemini"}) == "vertex"


def test_provider_env_read_from_dotenv(monkeypatch, tmp_path):
    env = tmp_path / ".env"
    env.write_text("P2V_PROVIDER=vertex\n")
    gi.load_env_files(str(env), SPEC)
    assert gi.resolve_provider(None, {}) == "vertex"


def test_unknown_provider_exits(fake_client):
    with pytest.raises(SystemExit) as e:
        gi.make_client("flux", None, SPEC)
    assert "flux" in str(e.value)


# --- gemini: API key path unchanged ---

def test_gemini_uses_api_key(fake_client, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k-123")
    client = gi.make_client("gemini", None, SPEC)
    assert client.kwargs == {"api_key": "k-123"}


def test_gemini_without_key_exits(fake_client):
    with pytest.raises(SystemExit) as e:
        gi.make_client("gemini", None, SPEC)
    assert "GEMINI_API_KEY" in str(e.value)


# --- vertex: keyless ---

def test_vertex_requires_project(fake_client):
    with pytest.raises(SystemExit) as e:
        gi.make_client("vertex", None, SPEC)
    assert "GOOGLE_CLOUD_PROJECT" in str(e.value)


def test_vertex_uses_adc_by_default(fake_client, monkeypatch):
    monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", "proj-a")
    client = gi.make_client("vertex", None, SPEC)
    assert client.kwargs == {"vertexai": True, "project": "proj-a",
                             "location": "global", "credentials": None}


def test_vertex_location_override(fake_client, monkeypatch):
    monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", "proj-a")
    monkeypatch.setenv("GOOGLE_CLOUD_LOCATION", "us-central1")
    assert gi.make_client("vertex", None, SPEC).kwargs["location"] == "us-central1"


def test_vertex_gcloud_account_token(fake_client, monkeypatch):
    monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", "proj-a")
    monkeypatch.setenv("P2V_GCLOUD_ACCOUNT", "me@example.com")
    calls = []

    def fake_run(cmd, **kwargs):
        calls.append(cmd)

        class R:
            stdout = "tok-xyz\n"
        return R()

    monkeypatch.setattr(gi.subprocess, "run", fake_run)
    client = gi.make_client("vertex", None, SPEC)
    assert calls == [["gcloud", "auth", "print-access-token", "--account=me@example.com"]]
    assert client.kwargs["credentials"].token == "tok-xyz"


def test_vertex_gcloud_failure_exits(fake_client, monkeypatch):
    monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", "proj-a")
    monkeypatch.setenv("P2V_GCLOUD_ACCOUNT", "me@example.com")

    def boom(cmd, **kwargs):
        raise gi.subprocess.CalledProcessError(1, cmd, stderr="Reauthentication failed")

    monkeypatch.setattr(gi.subprocess, "run", boom)
    with pytest.raises(SystemExit) as e:
        gi.make_client("vertex", None, SPEC)
    assert "gcloud auth login me@example.com" in str(e.value)
