"""SQLite WAL repository implementing ExperimentRepository with deterministic handle closing."""

from __future__ import annotations

import contextlib
from datetime import UTC, datetime
import json
from pathlib import Path
import sqlite3

from deep_neural_network.domain.models import ExperimentRunRecord, TaskSpec


class SqliteExperimentRepository:
    """Thread-safe / Windows-lock-safe SQLite repository using WAL and contextlib.closing."""

    def __init__(self, db_path: Path) -> None:
        self._db_path = db_path
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA foreign_keys=ON;")
        return conn

    def _init_schema(self) -> None:
        with contextlib.closing(self._connect()) as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS schema_migrations (
                    version INTEGER PRIMARY KEY,
                    applied_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS tasks (
                    task_id TEXT PRIMARY KEY,
                    phase INTEGER NOT NULL,
                    title TEXT NOT NULL,
                    status TEXT NOT NULL,
                    input_channels INTEGER NOT NULL,
                    input_height INTEGER NOT NULL,
                    input_width INTEGER NOT NULL,
                    supported_engines_json TEXT NOT NULL,
                    description TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS experiment_runs (
                    run_id TEXT PRIMARY KEY,
                    task_id TEXT NOT NULL REFERENCES tasks(task_id),
                    comparison_group_id TEXT,
                    engine TEXT NOT NULL,
                    dataset_source TEXT NOT NULL,
                    dataset_id TEXT NOT NULL,
                    seed INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    device TEXT NOT NULL,
                    primary_metric_name TEXT NOT NULL,
                    primary_accuracy REAL NOT NULL,
                    full_gallery_accuracy REAL,
                    macro_f1 REAL NOT NULL,
                    train_duration_ms REAL NOT NULL,
                    infer_latency_ms REAL NOT NULL,
                    parameter_count INTEGER NOT NULL,
                    config_json TEXT NOT NULL,
                    protocol_json TEXT NOT NULL,
                    metrics_json TEXT NOT NULL,
                    artifact_dir TEXT NOT NULL,
                    artifact_sha256 TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_runs_task_created
                    ON experiment_runs(task_id, created_at DESC);

                CREATE INDEX IF NOT EXISTS idx_runs_comparison_group
                    ON experiment_runs(comparison_group_id);
                """
            )
            conn.execute(
                """
                INSERT OR IGNORE INTO schema_migrations (version, applied_at)
                VALUES (1, ?);
                """,
                (datetime.now(UTC).isoformat(),),
            )
            conn.commit()

    def sync_tasks(self, tasks: tuple[TaskSpec, ...]) -> None:
        now_iso = datetime.now(UTC).isoformat()
        with contextlib.closing(self._connect()) as conn:
            for spec in tasks:
                conn.execute(
                    """
                    INSERT INTO tasks (
                        task_id, phase, title, status,
                        input_channels, input_height, input_width,
                        supported_engines_json, description, updated_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(task_id) DO UPDATE SET
                        phase = excluded.phase,
                        title = excluded.title,
                        status = excluded.status,
                        input_channels = excluded.input_channels,
                        input_height = excluded.input_height,
                        input_width = excluded.input_width,
                        supported_engines_json = excluded.supported_engines_json,
                        description = excluded.description,
                        updated_at = excluded.updated_at;
                    """,
                    (
                        spec.task_id,
                        spec.phase,
                        spec.title,
                        spec.status,
                        spec.input_channels,
                        spec.input_height,
                        spec.input_width,
                        json.dumps(list(spec.supported_engines), ensure_ascii=False),
                        spec.description,
                        now_iso,
                    ),
                )
            conn.commit()

    def save_run(self, record: ExperimentRunRecord) -> None:
        with contextlib.closing(self._connect()) as conn:
            conn.execute(
                """
                INSERT INTO experiment_runs (
                    run_id, task_id, comparison_group_id, engine,
                    dataset_source, dataset_id, seed, status, device,
                    primary_metric_name, primary_accuracy, full_gallery_accuracy, macro_f1,
                    train_duration_ms, infer_latency_ms, parameter_count,
                    config_json, protocol_json, metrics_json,
                    artifact_dir, artifact_sha256, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    record.run_id,
                    record.task_id,
                    record.comparison_group_id,
                    record.engine,
                    record.dataset_source,
                    record.dataset_id,
                    record.seed,
                    record.status,
                    record.device,
                    record.primary_metric_name,
                    record.primary_accuracy,
                    record.full_gallery_accuracy,
                    record.macro_f1,
                    record.train_duration_ms,
                    record.infer_latency_ms,
                    record.parameter_count,
                    record.config_json,
                    record.protocol_json,
                    record.metrics_json,
                    record.artifact_dir,
                    record.artifact_sha256,
                    record.created_at,
                ),
            )
            conn.commit()

    def get_run(self, run_id: str) -> ExperimentRunRecord | None:
        with contextlib.closing(self._connect()) as conn:
            row = conn.execute(
                "SELECT * FROM experiment_runs WHERE run_id = ?;",
                (run_id,),
            ).fetchone()
            return self._row_to_record(row) if row is not None else None

    @staticmethod
    def _build_run_filter_clause(
        *,
        task_id: str | None = None,
        comparison_group_id: str | None = None,
        engine: str | None = None,
        dataset_source: str | None = None,
        require_group: bool = False,
    ) -> tuple[str, list[object]]:
        clauses: list[str] = []
        params: list[object] = []
        if require_group:
            clauses.append("comparison_group_id IS NOT NULL")
        if task_id is not None:
            clauses.append("task_id = ?")
            params.append(task_id)
        if comparison_group_id is not None:
            clauses.append("comparison_group_id = ?")
            params.append(comparison_group_id)
        if engine is not None:
            clauses.append("engine = ?")
            params.append(engine)
        if dataset_source is not None:
            clauses.append("dataset_source = ?")
            params.append(dataset_source)
        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        return where_sql, params

    def list_runs(
        self,
        *,
        task_id: str | None = None,
        comparison_group_id: str | None = None,
        engine: str | None = None,
        dataset_source: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[ExperimentRunRecord, ...]:
        where_sql, params = self._build_run_filter_clause(
            task_id=task_id,
            comparison_group_id=comparison_group_id,
            engine=engine,
            dataset_source=dataset_source,
        )
        sql = f"""
            SELECT * FROM experiment_runs
            {where_sql}
            ORDER BY created_at DESC, run_id ASC
            LIMIT ? OFFSET ?;
        """
        params.extend([max(1, limit), max(0, offset)])
        with contextlib.closing(self._connect()) as conn:
            rows = conn.execute(sql, tuple(params)).fetchall()
            return tuple(self._row_to_record(r) for r in rows)

    def count_runs(
        self,
        *,
        task_id: str | None = None,
        comparison_group_id: str | None = None,
        engine: str | None = None,
        dataset_source: str | None = None,
    ) -> int:
        where_sql, params = self._build_run_filter_clause(
            task_id=task_id,
            comparison_group_id=comparison_group_id,
            engine=engine,
            dataset_source=dataset_source,
        )
        sql = f"SELECT COUNT(*) AS cnt FROM experiment_runs {where_sql};"
        with contextlib.closing(self._connect()) as conn:
            row = conn.execute(sql, tuple(params)).fetchone()
            return int(row["cnt"]) if row is not None else 0

    def list_comparison_group_ids(
        self,
        *,
        task_id: str | None = None,
        dataset_source: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[str, ...]:
        where_sql, params = self._build_run_filter_clause(
            task_id=task_id,
            dataset_source=dataset_source,
            require_group=True,
        )
        sql = f"""
            SELECT comparison_group_id, MAX(created_at) AS latest_created_at
            FROM experiment_runs
            {where_sql}
            GROUP BY comparison_group_id
            ORDER BY latest_created_at DESC, comparison_group_id DESC
            LIMIT ? OFFSET ?;
        """
        params.extend([max(1, limit), max(0, offset)])
        with contextlib.closing(self._connect()) as conn:
            rows = conn.execute(sql, tuple(params)).fetchall()
            return tuple(str(r["comparison_group_id"]) for r in rows)

    def count_comparison_groups(
        self,
        *,
        task_id: str | None = None,
        dataset_source: str | None = None,
    ) -> int:
        where_sql, params = self._build_run_filter_clause(
            task_id=task_id,
            dataset_source=dataset_source,
            require_group=True,
        )
        sql = f"""
            SELECT COUNT(DISTINCT comparison_group_id) AS cnt
            FROM experiment_runs
            {where_sql};
        """
        with contextlib.closing(self._connect()) as conn:
            row = conn.execute(sql, tuple(params)).fetchone()
            return int(row["cnt"]) if row is not None else 0

    @staticmethod
    def _row_to_record(row: sqlite3.Row) -> ExperimentRunRecord:
        full_gal = row["full_gallery_accuracy"]
        return ExperimentRunRecord(
            run_id=str(row["run_id"]),
            task_id=str(row["task_id"]),
            comparison_group_id=(
                str(row["comparison_group_id"]) if row["comparison_group_id"] is not None else None
            ),
            engine=str(row["engine"]),
            dataset_source=str(row["dataset_source"]),
            dataset_id=str(row["dataset_id"]),
            seed=int(row["seed"]),
            status=str(row["status"]),
            device=str(row["device"]),
            primary_metric_name=str(row["primary_metric_name"]),
            primary_accuracy=float(row["primary_accuracy"]),
            full_gallery_accuracy=float(full_gal) if full_gal is not None else None,
            macro_f1=float(row["macro_f1"]),
            train_duration_ms=float(row["train_duration_ms"]),
            infer_latency_ms=float(row["infer_latency_ms"]),
            parameter_count=int(row["parameter_count"]),
            config_json=str(row["config_json"]),
            protocol_json=str(row["protocol_json"]),
            metrics_json=str(row["metrics_json"]),
            artifact_dir=str(row["artifact_dir"]),
            artifact_sha256=str(row["artifact_sha256"]),
            created_at=str(row["created_at"]),
        )
