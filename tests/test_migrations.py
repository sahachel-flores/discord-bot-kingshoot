import os
import sqlite3
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_alembic_upgrade_head_creates_templates_table(tmp_path):
    database_path = tmp_path / "migration_test.db"
    env = os.environ.copy()
    env["DATABASE_URL"] = f"sqlite+aiosqlite:///{database_path}"

    result = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=REPO_ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    with sqlite3.connect(database_path) as connection:
        columns = [
            row[1] for row in connection.execute("PRAGMA table_info(templates)")
        ]
    assert columns == [
        "id",
        "name",
        "content",
        "is_active",
        "created_at",
        "updated_at",
    ]
