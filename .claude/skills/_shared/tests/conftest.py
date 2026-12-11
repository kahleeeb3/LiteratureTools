"""Make the shared helpers and each skill's scripts importable in tests."""
import sys
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[2]  # .claude/skills
for path in [SKILLS / "_shared", *sorted(SKILLS.glob("*/scripts"))]:
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))
