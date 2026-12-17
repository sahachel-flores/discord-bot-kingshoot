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
        "kingshot_content",
    ]


def test_add_kingshot_content_migration_preserves_existing_rows(tmp_path):
    database_path = tmp_path / "existing_rows.db"
    env = os.environ.copy()
    env["DATABASE_URL"] = f"sqlite+aiosqlite:///{database_path}"

    previous = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "ad1798a330c2"],
        cwd=REPO_ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert previous.returncode == 0, previous.stderr

    with sqlite3.connect(database_path) as connection:
        connection.execute(
            "INSERT INTO templates (name, content, is_active) "
            "VALUES ('Bear Hunt', 'Hello', 1)"
        )

    upgrade = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=REPO_ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert upgrade.returncode == 0, upgrade.stderr

    with sqlite3.connect(database_path) as connection:
        row = connection.execute(
            "SELECT name, content, kingshot_content FROM templates"
        ).fetchone()
        column_info = {
            row[1]: row for row in connection.execute("PRAGMA table_info(templates)")
        }
    assert row == ("Bear Hunt", "Hello", "")
    assert column_info["kingshot_content"][3] == 1  # NOT NULL
    assert column_info["kingshot_content"][4] is None  # no leftover default
