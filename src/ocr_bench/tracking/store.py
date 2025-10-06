from __future__ import annotations
import sqlite3
import time
import json
import os
import uuid
from typing import Dict, Any, List, Optional
from pathlib import Path


class TrackingStore:
    def __init__(self, db_path: str, root_runs: str):
        self.db_path = db_path
        self.root = Path(root_runs)
        self.root.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(db_path)
        self._init()

    def _init(self):
        c = self.conn.cursor()
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS runs(
                id TEXT PRIMARY KEY,
                type TEXT,
                name TEXT,
                started_at REAL,
                finished_at REAL,
                status TEXT,
                params TEXT,
                metrics TEXT,
                tags TEXT,
                artifacts_dir TEXT
            )
            """
        )
        self.conn.commit()

    def start_run(self, rtype: str, name: str, params: Dict[str, Any] | None = None, tags: Dict[str, str] | None = None) -> str:
        run_id = uuid.uuid4().hex[:12]
        artifacts_dir = str(self.root / run_id)
        Path(artifacts_dir).mkdir(parents=True, exist_ok=True)
        c = self.conn.cursor()
        c.execute(
            "INSERT INTO runs VALUES(?,?,?,?,?,?,?,?,?,?)",
            (
                run_id,
                rtype,
                name,
                time.time(),
                None,
                "running",
                json.dumps(params or {}),
                json.dumps({}),
                json.dumps(tags or {}),
                artifacts_dir,
            ),
        )
        self.conn.commit()
        return run_id

    def finish_run(self, run_id: str, status: str, metrics: Dict[str, Any] | None = None) -> None:
        c = self.conn.cursor()
        c.execute(
            "UPDATE runs SET finished_at=?, status=?, metrics=? WHERE id=?",
            (time.time(), status, json.dumps(metrics or {}), run_id),
        )
        self.conn.commit()

    def get_run(self, run_id: str) -> Optional[Dict[str, Any]]:
        c = self.conn.cursor()
        c.execute("SELECT * FROM runs WHERE id=?", (run_id,))
        row = c.fetchone()
        return self._row_to_dict(row) if row else None

    def list_runs(self, limit: int = 100) -> List[Dict[str, Any]]:
        c = self.conn.cursor()
        c.execute("SELECT * FROM runs ORDER BY started_at DESC LIMIT ?", (limit,))
        rows = c.fetchall()
        return [self._row_to_dict(r) for r in rows]

    def _row_to_dict(self, row: tuple) -> Dict[str, Any]:
        keys = [
            "id",
            "type",
            "name",
            "started_at",
            "finished_at",
            "status",
            "params",
            "metrics",
            "tags",
            "artifacts_dir",
        ]
        d = dict(zip(keys, row))
        for k in ("params", "metrics", "tags"):
            try:
                d[k] = json.loads(d[k]) if d[k] else {}
            except Exception:
                d[k] = {}
        return d