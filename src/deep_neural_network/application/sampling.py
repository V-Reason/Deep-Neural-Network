"""Assignment 1 seeded gallery (10-15) & probe (5-10) sampling and evaluation metrics."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

from deep_neural_network.domain.errors import ProtocolSamplingError
from deep_neural_network.domain.models import (
    EvaluationMetrics,
    RawFaceDataset,
    SampledSplit,
    SamplingConfig,
    SubjectMetric,
)


def sample_assignment1_split(
    dataset: RawFaceDataset,
    config: SamplingConfig,
) -> SampledSplit:
    """Sample K in [10,15] gallery and M in [5,10] probe subjects with train/holdout split."""
    unique_labels = np.unique(dataset.labels)
    total_subjects = int(unique_labels.size)
    if total_subjects < config.gallery_size:
        raise ProtocolSamplingError(
            f"Dataset has only {total_subjects} distinct subjects, "
            f"fewer than gallery_size={config.gallery_size}."
        )

    rng = np.random.default_rng(config.seed)
    chosen_raw_labels = np.sort(rng.choice(unique_labels, size=config.gallery_size, replace=False))

    class_subject_ids: list[str] = []
    train_imgs: list[NDArray[np.float32]] = []
    train_lbls: list[NDArray[np.int64]] = []
    test_imgs_by_class: dict[int, NDArray[np.float32]] = {}
    test_lbls_by_class: dict[int, NDArray[np.int64]] = {}

    for local_cls, raw_label_val in enumerate(chosen_raw_labels):
        raw_idx = int(raw_label_val)
        class_subject_ids.append(dataset.subject_ids[raw_idx])
        subject_indices = np.flatnonzero(dataset.labels == raw_idx)
        n_count = int(subject_indices.size)
        if n_count < 2:
            raise ProtocolSamplingError(
                f"Subject '{dataset.subject_ids[raw_idx]}' has {n_count} images; "
                "need >= 2 for train/test split."
            )

        perm = rng.permutation(subject_indices)
        n_train = max(1, min(n_count - 1, int(round(n_count * config.train_ratio))))
        tr_idx = perm[:n_train]
        te_idx = perm[n_train:]

        train_imgs.append(dataset.images[tr_idx])
        train_lbls.append(np.full((tr_idx.size,), local_cls, dtype=np.int64))
        test_imgs_by_class[local_cls] = dataset.images[te_idx]
        test_lbls_by_class[local_cls] = np.full((te_idx.size,), local_cls, dtype=np.int64)

    probe_local_classes = tuple(
        int(c)
        for c in np.sort(
            rng.choice(
                np.arange(config.gallery_size, dtype=np.int64),
                size=config.probe_size,
                replace=False,
            )
        )
    )

    x_train = np.concatenate(train_imgs, axis=0)
    y_train = np.concatenate(train_lbls, axis=0)
    x_gallery_test = np.concatenate(
        [test_imgs_by_class[c] for c in range(config.gallery_size)], axis=0
    )
    y_gallery_test = np.concatenate(
        [test_lbls_by_class[c] for c in range(config.gallery_size)], axis=0
    )
    x_probe_test = np.concatenate([test_imgs_by_class[c] for c in probe_local_classes], axis=0)
    y_probe_test = np.concatenate([test_lbls_by_class[c] for c in probe_local_classes], axis=0)

    return SampledSplit(
        class_subject_ids=tuple(class_subject_ids),
        probe_class_indices=probe_local_classes,
        x_train=x_train,
        y_train=y_train,
        x_gallery_test=x_gallery_test,
        y_gallery_test=y_gallery_test,
        x_probe_test=x_probe_test,
        y_probe_test=y_probe_test,
    )


def compute_evaluation_metrics(
    *,
    y_probe_true: NDArray[np.int64],
    probe_proba: NDArray[np.float64],
    y_gallery_true: NDArray[np.int64],
    gallery_proba: NDArray[np.float64],
    class_subject_ids: tuple[str, ...],
    probe_class_indices: tuple[int, ...],
) -> EvaluationMetrics:
    """Compute probe top-1/top-3 accuracy, full gallery accuracy, confusion matrix & macro-F1."""
    num_classes = len(class_subject_ids)
    probe_preds = np.argmax(probe_proba, axis=1)
    gallery_preds = np.argmax(gallery_proba, axis=1)

    probe_acc = float(np.mean(probe_preds == y_probe_true))
    full_gallery_acc = float(np.mean(gallery_preds == y_gallery_true))

    top_k = min(3, num_classes)
    top3_indices = np.argsort(-probe_proba, axis=1)[:, :top_k]
    probe_top3_acc = float(np.mean(np.any(top3_indices == y_probe_true[:, np.newaxis], axis=1)))

    cm = np.zeros((num_classes, num_classes), dtype=np.int64)
    for truth, pred in zip(y_probe_true, probe_preds, strict=True):
        cm[int(truth), int(pred)] += 1

    probe_set = set(probe_class_indices)
    per_subject: list[SubjectMetric] = []
    probe_f1s: list[float] = []

    for cls_idx, subject_id in enumerate(class_subject_ids):
        tp = int(cm[cls_idx, cls_idx])
        fp = int(np.sum(cm[:, cls_idx]) - tp)
        fn = int(np.sum(cm[cls_idx, :]) - tp)
        support = int(np.sum(cm[cls_idx, :]))
        precision = float(tp / (tp + fp)) if (tp + fp) > 0 else 0.0
        recall = float(tp / (tp + fn)) if (tp + fn) > 0 else 0.0
        f1 = (
            float(2.0 * precision * recall / (precision + recall))
            if (precision + recall) > 0.0
            else 0.0
        )
        is_probe = cls_idx in probe_set
        if is_probe:
            probe_f1s.append(f1)
        per_subject.append(
            SubjectMetric(
                class_index=cls_idx,
                subject_id=subject_id,
                is_probe=is_probe,
                precision=precision,
                recall=recall,
                f1=f1,
                support=support,
            )
        )

    macro_f1 = float(np.mean(probe_f1s)) if probe_f1s else 0.0
    cm_tuple = tuple(tuple(int(v) for v in row) for row in cm)
    return EvaluationMetrics(
        probe_accuracy=probe_acc,
        probe_top3_accuracy=probe_top3_acc,
        full_gallery_accuracy=full_gallery_acc,
        macro_f1=macro_f1,
        confusion_matrix=cm_tuple,
        per_subject_metrics=tuple(per_subject),
    )
