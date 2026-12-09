"""Leakage-aware chronological evaluation utilities for probabilistic forecasts.

This module evaluates timestamped out-of-sample predictions. It does not train a
model or imply that historical results predict future performance.
"""
from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from datetime import datetime
import math
from typing import Any


def _timestamp(value: Any) -> datetime:
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError("timestamp must be ISO-8601.") from exc
    else:
        raise ValueError("timestamp must be a datetime or ISO-8601 string.")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timestamp must include a timezone.")
    return parsed


def chronological_splits(
    records: Sequence[Mapping[str, Any]],
    *,
    min_train_size: int,
    test_size: int,
    step_size: int | None = None,
) -> list[dict[str, Any]]:
    """Return expanding-window train/test index splits ordered strictly by time.

    Records are sorted by timestamp. Every test window occurs after its training
    window; callers must fit transformations/models on train indices only.
    """
    if min_train_size < 1 or test_size < 1:
        raise ValueError("min_train_size and test_size must be positive.")
    step = test_size if step_size is None else step_size
    if step < 1:
        raise ValueError("step_size must be positive.")
    indexed = [(i, _timestamp(row.get("timestamp"))) for i, row in enumerate(records)]
    indexed.sort(key=lambda item: (item[1], item[0]))
    ordered = [item[0] for item in indexed]
    splits = []
    train_end = min_train_size
    while train_end + test_size <= len(ordered):
        train_indices = ordered[:train_end]
        test_indices = ordered[train_end:train_end + test_size]
        train_max = max(_timestamp(records[i]["timestamp"]) for i in train_indices)
        test_min = min(_timestamp(records[i]["timestamp"]) for i in test_indices)
        if train_max >= test_min:
            raise ValueError("Training and test timestamps must be strictly separated.")
        splits.append({
            "train_indices": train_indices,
            "test_indices": test_indices,
            "train_end": train_max.isoformat(),
            "test_start": test_min.isoformat(),
        })
        train_end += step
    if not splits:
        raise ValueError("Not enough records for the requested chronological split.")
    return splits


def evaluate_probability_records(
    records: Iterable[Mapping[str, Any]],
    *,
    bins: int = 10,
) -> dict[str, Any]:
    """Compute multiclass Brier score, log loss, and top-label calibration.

    Each record requires timezone-aware timestamp, a probability mapping, and
    an actual class. All rows must describe the same outcome class space.
    """
    if not 2 <= bins <= 50:
        raise ValueError("bins must be between 2 and 50.")
    rows = list(records)
    if not rows:
        raise ValueError("At least one forecast record is required.")
    validated = []
    classes: tuple[str, ...] | None = None
    for row in rows:
        _timestamp(row.get("timestamp"))
        probabilities = row.get("probabilities")
        actual = row.get("actual")
        if not isinstance(probabilities, Mapping) or len(probabilities) < 2:
            raise ValueError("Each record needs at least two outcome probabilities.")
        labels = tuple(sorted(str(k) for k in probabilities))
        if classes is None:
            classes = labels
        elif labels != classes:
            raise ValueError("All records must use the same outcome classes.")
        values = {str(k): float(v) for k, v in probabilities.items()}
        if any(not math.isfinite(v) or v < 0 or v > 1 for v in values.values()):
            raise ValueError("Probabilities must be finite and between 0 and 1.")
        if not math.isclose(sum(values.values()), 1.0, abs_tol=1e-6):
            raise ValueError("Each probability distribution must sum to 1.")
        actual = str(actual)
        if actual not in values:
            raise ValueError("Actual outcome must be one of the probability classes.")
        brier = sum((p - (1.0 if label == actual else 0.0)) ** 2 for label, p in values.items())
        log_loss = -math.log(max(values[actual], 1e-15))
        confidence_label, confidence = max(values.items(), key=lambda item: item[1])
        validated.append({
            "brier": brier,
            "log_loss": log_loss,
            "confidence": confidence,
            "correct": confidence_label == actual,
        })

    calibration = []
    for index in range(bins):
        lower = index / bins
        upper = (index + 1) / bins
        members = [
            row for row in validated
            if lower <= row["confidence"] < upper
            or (index == bins - 1 and row["confidence"] == 1.0)
        ]
        calibration.append({
            "lower": round(lower, 4),
            "upper": round(upper, 4),
            "count": len(members),
            "mean_confidence": round(sum(x["confidence"] for x in members) / len(members), 6) if members else None,
            "empirical_accuracy": round(sum(x["correct"] for x in members) / len(members), 6) if members else None,
        })

    return {
        "forecasts_evaluated": len(validated),
        "classes": list(classes or ()),
        "mean_multiclass_brier_score": round(sum(x["brier"] for x in validated) / len(validated), 6),
        "mean_log_loss": round(sum(x["log_loss"] for x in validated) / len(validated), 6),
        "top_label_calibration": calibration,
        "interpretation": "Lower Brier score and log loss are better. Calibration bins are descriptive and require adequate sample sizes; they are not a guarantee of future performance.",
    }
