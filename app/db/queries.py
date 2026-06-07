"""
db/queries.py — SQL query loader.

Reads every *.sql file under db/queries/ at import time and exposes a
typed registry so services can call:

    sql = get_queries()
    row = await conn.fetchrow(sql["get_item"], item_id)

Query files use the convention:

    -- name: <identifier>
    SELECT ...;

Everything between two "-- name:" markers (or end of file) belongs to
that query name.  Leading/trailing whitespace is stripped.
"""

import re
from pathlib import Path

_QUERIES_DIR = Path(__file__).parent / "queries"
_NAME_RE = re.compile(r"--\s*name:\s*(\w+)")

# Registry populated once at module load
_registry: dict[str, str] = {}


def _load_file(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    current_name: str | None = None
    current_lines: list[str] = []

    for line in text.splitlines():
        m = _NAME_RE.match(line.strip())
        if m:
            if current_name:
                sql = "\n".join(current_lines).strip()
                if sql:
                    _registry[current_name] = sql
            current_name = m.group(1)
            current_lines = []
        else:
            current_lines.append(line)

    if current_name:
        sql = "\n".join(current_lines).strip()
        if sql:
            _registry[current_name] = sql


def _load_all() -> None:
    for sql_file in sorted(_QUERIES_DIR.glob("*.sql")):
        _load_file(sql_file)


_load_all()


def get_queries() -> dict[str, str]:
    """Return the full query registry (read-only view)."""
    return _registry


def get_query(name: str) -> str:
    """Return a single query by name, raising KeyError if not found."""
    try:
        return _registry[name]
    except KeyError:
        available = ", ".join(sorted(_registry))
        raise KeyError(
            f"SQL query {name!r} not found. Available: {available}"
        ) from None
