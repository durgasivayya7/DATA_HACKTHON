import json
import os
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Optional, Tuple

import psycopg2
from psycopg2.extras import execute_values


@dataclass(frozen=True)
class SaveResult:
    dataset_id: str
    row_count: int
    uploaded_at_iso: str


def get_database_url(st_secrets: Optional[Dict[str, Any]] = None) -> Optional[str]:
    """
    Resolve DATABASE_URL from (1) Streamlit secrets, then (2) environment variables.
    """
    if st_secrets and isinstance(st_secrets, dict):
        val = st_secrets.get("DATABASE_URL") or st_secrets.get("database_url")
        if val:
            return str(val)
    return os.getenv("DATABASE_URL")


def _connect(database_url: str):
    return psycopg2.connect(database_url)


def ensure_schema(database_url: str) -> None:
    """
    Create tables used by the app, if they don't exist.
    """
    ddl = """
    CREATE TABLE IF NOT EXISTS aadhaar_uploads (
        dataset_id UUID PRIMARY KEY,
        filename TEXT,
        uploaded_at TIMESTAMPTZ NOT NULL,
        row_count INTEGER NOT NULL,
        columns_json JSONB NOT NULL
    );

    CREATE TABLE IF NOT EXISTS aadhaar_enrolments (
        id BIGSERIAL PRIMARY KEY,
        dataset_id UUID NOT NULL REFERENCES aadhaar_uploads(dataset_id) ON DELETE CASCADE,
        row_data JSONB NOT NULL
    );

    CREATE INDEX IF NOT EXISTS idx_aadhaar_enrolments_dataset_id ON aadhaar_enrolments(dataset_id);
    """
    with _connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.execute(ddl)


def save_dataframe_jsonb(
    *,
    database_url: str,
    filename: str,
    columns: List[str],
    records: Iterable[Dict[str, Any]],
    chunk_size: int = 5000,
    progress_cb: Optional[Any] = None,
) -> SaveResult:
    """
    Persist uploaded CSV into Postgres:
    - Adds a row in aadhaar_uploads (metadata)
    - Inserts each row into aadhaar_enrolments as JSONB (row_data)
    """
    dataset_id = str(uuid.uuid4())
    uploaded_at = datetime.now(timezone.utc)
    uploaded_at_iso = uploaded_at.isoformat()

    cols_json = json.dumps(columns)

    # We'll insert rows in chunks for speed/memory
    batch: List[Dict[str, Any]] = []
    inserted = 0

    with _connect(database_url) as conn:
        with conn.cursor() as cur:
            # Insert metadata first (row_count updated at end)
            cur.execute(
                """
                INSERT INTO aadhaar_uploads(dataset_id, filename, uploaded_at, row_count, columns_json)
                VALUES (%s, %s, %s, 0, %s::jsonb)
                """,
                (dataset_id, filename, uploaded_at, cols_json),
            )

            def flush():
                nonlocal batch, inserted
                if not batch:
                    return

                values = [(dataset_id, json.dumps(r, default=str)) for r in batch]
                execute_values(
                    cur,
                    "INSERT INTO aadhaar_enrolments(dataset_id, row_data) VALUES %s",
                    values,
                    template="(%s, %s::jsonb)",
                    page_size=min(chunk_size, 5000),
                )
                inserted += len(batch)
                batch = []
                if progress_cb:
                    progress_cb(inserted)

            for r in records:
                batch.append(r)
                if len(batch) >= chunk_size:
                    flush()
            flush()

            # Update row_count once done
            cur.execute(
                "UPDATE aadhaar_uploads SET row_count = %s WHERE dataset_id = %s",
                (inserted, dataset_id),
            )

    return SaveResult(dataset_id=dataset_id, row_count=inserted, uploaded_at_iso=uploaded_at_iso)

