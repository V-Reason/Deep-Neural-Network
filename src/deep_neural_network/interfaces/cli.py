"""CLI (`dnn`) for tasks, offline samples, training, comparison, and inference."""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from dataclasses import asdict
import json
from pathlib import Path
import sys
from typing import cast

from deep_neural_network.domain.errors import DomainError
from deep_neural_network.domain.models import (
    ActivationKind,
    DatasetSource,
    DevicePolicy,
    ExperimentRunRecord,
    FeatureConfig,
    FeatureMode,
    OptimizerKind,
    SamplingConfig,
    TrainingConfig,
)
from deep_neural_network.infra.datasets import export_synthetic_face_directory
from deep_neural_network.interfaces.container import AppContainer, build_container


def _add_common_storage_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--db-path",
        type=Path,
        default=Path("data/experiments.sqlite3"),
        help="Path to SQLite database file.",
    )
    parser.add_argument(
        "--artifacts-dir",
        type=Path,
        default=Path("data/artifacts"),
        help="Directory for persisted run artifacts.",
    )
    parser.add_argument(
        "--cache-dir",
        type=Path,
        default=Path("data/cache"),
        help="Directory for cached datasets.",
    )
    parser.add_argument(
        "--format",
        dest="output_format",
        choices=("table", "json"),
        default="table",
        help="Output format.",
    )


def _add_training_args(parser: argparse.ArgumentParser, *, include_engine: bool) -> None:
    if include_engine:
        parser.add_argument(
            "--engine",
            choices=("numpy_mlp", "pytorch_mlp"),
            default="numpy_mlp",
            help="Classifier engine to train.",
        )
    parser.add_argument(
        "--dataset-source",
        choices=("olivetti", "directory"),
        default="olivetti",
        help="Dataset source.",
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=None,
        help="Root directory for dataset-source=directory.",
    )
    parser.add_argument(
        "--npz-path",
        type=Path,
        default=None,
        help="Optional local Olivetti .npz file to import and cache.",
    )
    parser.add_argument("--seed", type=int, default=42, help="Random seed.")
    parser.add_argument(
        "--gallery-size",
        type=int,
        default=12,
        help="Number of gallery subjects K in [10, 15].",
    )
    parser.add_argument(
        "--probe-size",
        type=int,
        default=8,
        help="Number of probe subjects M in [5, min(10, gallery_size)].",
    )
    parser.add_argument(
        "--train-ratio",
        type=float,
        default=0.7,
        help="Per-subject train split ratio in [0.5, 0.85].",
    )
    parser.add_argument(
        "--feature-mode",
        choices=("pca", "raw_zscore"),
        default="pca",
        help="Feature extraction mode.",
    )
    parser.add_argument(
        "--pca-components",
        type=int,
        default=48,
        help="Requested number of PCA components.",
    )
    parser.add_argument(
        "--no-whiten",
        action="store_true",
        help="Disable PCA whitening.",
    )
    parser.add_argument("--hidden-dim", type=int, default=64, help="MLP hidden width.")
    parser.add_argument(
        "--activation",
        choices=("relu", "tanh", "sigmoid"),
        default="relu",
        help="Hidden activation function.",
    )
    parser.add_argument(
        "--optimizer",
        choices=("adam", "sgd_momentum"),
        default="adam",
        help="Optimizer algorithm.",
    )
    parser.add_argument("--learning-rate", type=float, default=0.01, help="Learning rate.")
    parser.add_argument("--weight-decay", type=float, default=1e-3, help="L2 weight decay.")
    parser.add_argument("--epochs", type=int, default=250, help="Training epochs.")
    parser.add_argument("--batch-size", type=int, default=16, help="Mini-batch size.")
    parser.add_argument(
        "--device",
        choices=("auto", "cpu", "cuda"),
        default="auto",
        help="Compute device policy (PyTorch engine).",
    )


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dnn",
        description="Deep Neural Network assignment CLI (NumPy vs PyTorch).",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_tasks = subparsers.add_parser("tasks", help="List registered Phase 1 and Phase 2 task slots.")
    _add_common_storage_args(p_tasks)

    p_export = subparsers.add_parser(
        "export-offline-sample",
        help="Generate deterministic synthetic 64x64 face PNG directory for offline testing.",
    )
    _add_common_storage_args(p_export)
    p_export.add_argument(
        "--out-dir",
        type=Path,
        default=Path("data/samples/offline_faces"),
        help="Destination directory for synthetic face PNGs.",
    )
    p_export.add_argument("--num-subjects", type=int, default=16, help="Number of subjects.")
    p_export.add_argument(
        "--images-per-subject",
        type=int,
        default=10,
        help="Number of images per subject.",
    )
    p_export.add_argument("--seed", type=int, default=42, help="Random seed.")

    p_train = subparsers.add_parser("train", help="Train and evaluate a single engine.")
    _add_common_storage_args(p_train)
    _add_training_args(p_train, include_engine=True)

    p_compare = subparsers.add_parser(
        "compare",
        help="Run fair paired comparison (numpy_mlp vs pytorch_mlp) on identical split and PCA.",
    )
    _add_common_storage_args(p_compare)
    _add_training_args(p_compare, include_engine=False)

    p_runs = subparsers.add_parser("runs", help="List persisted experiment runs.")
    _add_common_storage_args(p_runs)
    p_runs.add_argument("--task-id", type=str, default=None, help="Filter by task_id.")
    p_runs.add_argument(
        "--comparison-group-id",
        type=str,
        default=None,
        help="Filter by comparison_group_id.",
    )
    p_runs.add_argument("--engine", type=str, default=None, help="Filter by engine.")
    p_runs.add_argument("--limit", type=int, default=50, help="Maximum runs to list.")

    p_show = subparsers.add_parser("show-run", help="Show detailed info for a specific run_id.")
    _add_common_storage_args(p_show)
    p_show.add_argument("run_id", type=str, help="Run identifier.")

    p_infer = subparsers.add_parser("infer", help="Run single-image Top-K inference.")
    _add_common_storage_args(p_infer)
    p_infer.add_argument("--image", type=Path, required=True, help="Path to face image.")
    p_infer.add_argument(
        "--run-id", type=str, default=None, help="Target run_id (latest if omitted)."
    )
    p_infer.add_argument("--top-k", type=int, default=5, help="Number of Top-K predictions.")

    p_serve = subparsers.add_parser(
        "serve",
        help="Start FastAPI read-only experiment dashboard & inference server.",
    )
    _add_common_storage_args(p_serve)
    p_serve.add_argument("--host", type=str, default="127.0.0.1", help="Bind host address.")
    p_serve.add_argument("--port", type=int, default=8000, help="Bind TCP port.")
    p_serve.add_argument(
        "--samples-dir",
        type=Path,
        default=Path("data/samples/offline_faces"),
        help="Directory for read-only demo offline face samples.",
    )
    p_serve.add_argument(
        "--reload",
        action="store_true",
        help="Enable auto-reload for development (uses environment settings).",
    )

    return parser


def _print_json(payload: object) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def _record_summary_dict(rec: ExperimentRunRecord) -> dict[str, object]:
    return asdict(rec)


def _print_runs_table(runs: Sequence[ExperimentRunRecord]) -> None:
    if not runs:
        print("No experiment runs found.")
        return
    header = (
        f"{'RUN_ID':<34} {'ENGINE':<12} {'DATASET':<10} {'SEED':>4} "
        f"{'PROBE_ACC':>9} {'GAL_ACC':>8} {'MACRO_F1':>8} {'TRAIN_MS':>9} {'DEVICE':<6}"
    )
    print(header)
    print("-" * len(header))
    for r in runs:
        gal = f"{r.full_gallery_accuracy:.4f}" if r.full_gallery_accuracy is not None else "n/a"
        print(
            f"{r.run_id:<34} {r.engine:<12} {r.dataset_source:<10} {r.seed:>4} "
            f"{r.primary_accuracy:>9.4f} {gal:>8} {r.macro_f1:>8.4f} "
            f"{r.train_duration_ms:>9.1f} {r.device:<6}"
        )


def _handle_command(args: argparse.Namespace, container: AppContainer) -> int:
    cmd = str(args.command)
    fmt = str(args.output_format)

    if cmd == "tasks":
        tasks = container.experiment_service.list_tasks()
        if fmt == "json":
            _print_json({"tasks": [asdict(t) for t in tasks]})
        else:
            for t in tasks:
                engines = ", ".join(t.supported_engines)
                print(
                    f"[{t.status}] {t.task_id} (phase={t.phase}, "
                    f"input={t.input_channels}x{t.input_height}x{t.input_width}, engines={engines})"
                )
        return 0

    if cmd == "export-offline-sample":
        out_dir = export_synthetic_face_directory(
            args.out_dir,
            num_subjects=int(args.num_subjects),
            images_per_subject=int(args.images_per_subject),
            seed=int(args.seed),
        )
        payload = {
            "out_dir": str(out_dir),
            "num_subjects": int(args.num_subjects),
            "images_per_subject": int(args.images_per_subject),
            "seed": int(args.seed),
        }
        if fmt == "json":
            _print_json(payload)
        else:
            print(
                f"Exported {args.num_subjects} subjects x "
                f"{args.images_per_subject} images to {out_dir}"
            )
        return 0

    if cmd in ("train", "compare"):
        sampling_cfg = SamplingConfig(
            seed=int(args.seed),
            gallery_size=int(args.gallery_size),
            probe_size=int(args.probe_size),
            train_ratio=float(args.train_ratio),
        )
        feature_cfg = FeatureConfig(
            feature_mode=cast(FeatureMode, str(args.feature_mode)),
            pca_components=int(args.pca_components),
            whiten=not bool(args.no_whiten),
        )
        engine_name = str(args.engine) if cmd == "train" else "numpy_mlp"
        training_cfg = TrainingConfig(
            engine=engine_name,
            hidden_dim=int(args.hidden_dim),
            activation=cast(ActivationKind, str(args.activation)),
            optimizer=cast(OptimizerKind, str(args.optimizer)),
            learning_rate=float(args.learning_rate),
            weight_decay=float(args.weight_decay),
            epochs=int(args.epochs),
            batch_size=int(args.batch_size),
            seed=int(args.seed),
            device=cast(DevicePolicy, str(args.device)),
        )
        source = cast(DatasetSource, str(args.dataset_source))

        if cmd == "train":
            rec = container.experiment_service.train_single(
                dataset_source=source,
                sampling_config=sampling_cfg,
                feature_config=feature_cfg,
                training_config=training_cfg,
                data_dir=args.data_dir,
                npz_path=args.npz_path,
            )
            if fmt == "json":
                _print_json({"run": _record_summary_dict(rec)})
            else:
                _print_runs_table([rec])
            return 0

        rec_np, rec_pt = container.experiment_service.run_paired_comparison(
            dataset_source=source,
            sampling_config=sampling_cfg,
            feature_config=feature_cfg,
            base_training_config=training_cfg,
            data_dir=args.data_dir,
            npz_path=args.npz_path,
        )
        if fmt == "json":
            _print_json(
                {
                    "comparison_group_id": rec_np.comparison_group_id,
                    "runs": [_record_summary_dict(rec_np), _record_summary_dict(rec_pt)],
                }
            )
        else:
            print(f"Comparison Group: {rec_np.comparison_group_id}")
            _print_runs_table([rec_np, rec_pt])
        return 0

    if cmd == "runs":
        runs = container.experiment_service.list_runs(
            task_id=args.task_id,
            comparison_group_id=args.comparison_group_id,
            engine=args.engine,
            limit=int(args.limit),
        )
        if fmt == "json":
            _print_json({"runs": [_record_summary_dict(r) for r in runs]})
        else:
            _print_runs_table(runs)
        return 0

    if cmd == "show-run":
        found = container.experiment_service.get_run(str(args.run_id))
        if found is None:
            print(f"Run not found: {args.run_id}", file=sys.stderr)
            return 2
        if fmt == "json":
            _print_json({"run": _record_summary_dict(found)})
        else:
            _print_runs_table([found])
            print(f"Artifact Dir: {found.artifact_dir}")
            print(f"SHA-256:      {found.artifact_sha256}")
        return 0

    if cmd == "infer":
        out = container.inference_service.infer_from_path(
            args.image,
            run_id=args.run_id,
            top_k=int(args.top_k),
        )
        if fmt == "json":
            _print_json(asdict(out))
        else:
            print(
                f"Run: {out.run_id} ({out.engine}) -> Predicted: {out.predicted_subject_id} "
                f"(class={out.predicted_class_index}, confidence={out.confidence:.4f}, "
                f"latency={out.latency_ms:.2f}ms)"
            )
            for item in out.top_k:
                print(
                    f"  #{item.rank}: {item.subject_id} "
                    f"(class={item.class_index}, confidence={item.confidence:.4f})"
                )
        return 0

    if cmd == "serve":
        import uvicorn

        from deep_neural_network.interfaces.api import ApiSettings, create_app

        env_settings = ApiSettings.from_env()
        settings = ApiSettings(
            db_path=args.db_path,
            artifacts_dir=args.artifacts_dir,
            cache_dir=args.cache_dir,
            samples_dir=args.samples_dir,
            cors_origins=env_settings.cors_origins,
            max_upload_bytes=env_settings.max_upload_bytes,
        )
        if args.reload:
            uvicorn.run(
                "deep_neural_network.interfaces.api.app:create_default_app",
                host=str(args.host),
                port=int(args.port),
                reload=True,
                factory=True,
            )
        else:
            app = create_app(settings=settings, container=container)
            uvicorn.run(app, host=str(args.host), port=int(args.port))
        return 0

    print(f"Unknown command: {cmd}", file=sys.stderr)
    return 2


def main(argv: Sequence[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)
    try:
        container = build_container(
            db_path=args.db_path,
            artifacts_dir=args.artifacts_dir,
            cache_dir=args.cache_dir,
        )
        return _handle_command(args, container)
    except DomainError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:
        print(f"Unexpected error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
