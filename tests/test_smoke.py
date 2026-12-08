"""Smoke test: proves pytest is wired up. Real tests are added phase by phase."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_project_folders_exist():
    for folder in [
        "data/docs",
        "db",
        "mcp_server",
        "rag",
        "guardrails",
        "graph",
        "gateway",
        "evals",
    ]:
        assert (ROOT / folder).is_dir(), f"missing folder: {folder}"


def test_env_example_lists_required_keys():
    text = (ROOT / ".env.example").read_text()
    for key in ["GOOGLE_API_KEY", "GEMINI_MODEL", "JWT_SECRET", "LANGSMITH_API_KEY"]:
        assert key in text, f".env.example is missing {key}"
