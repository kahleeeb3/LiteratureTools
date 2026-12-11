"""Settings: environment variables first, then the `.env` file at the repo root."""
from __future__ import annotations

import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]  # tools/zotkit/zotkit/config.py -> repo root
ENV_PATH = REPO_ROOT / ".env"
FULLTEXT_DIR = REPO_ROOT / "cache" / "fulltext"  # pdf2md's <citekey>.md files (docs/zotero-structure.md#full-text-local)
KEY_URL = "https://www.zotero.org/settings/keys/new"


def _load_env_file() -> dict[str, str]:
    env: dict[str, str] = {}
    if ENV_PATH.exists():
        for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


_FILE_ENV = _load_env_file()


def get(name: str) -> str | None:
    """Return a setting; a real environment variable wins over `.env`. Empty counts as unset."""
    return os.environ.get(name) or _FILE_ENV.get(name) or None


def die(msg: str, code: int = 1):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(code)


def note(msg: str):
    print(msg, file=sys.stderr)
