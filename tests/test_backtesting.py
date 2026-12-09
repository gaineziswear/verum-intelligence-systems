import pytest

from verum_intelligence.forecasting.backtesting import (
    chronological_splits,
    evaluate_probability_records,
)


def test_chronological_splits_are_expanding_and_leakage_free():
    rows = [
        {"timestamp": "2025-01-03T12:00:00Z"},
        {"timestamp": "2025-01-01T12:00:00Z"},
        {"timestamp": "2025-01-04T12:00:00Z"},
        {"timestamp": "2025-01-02T12:00:00Z"},
        {"timestamp": "2025-01-05T12:00:00Z"},
    ]
    splits = chronological_splits(rows, min_train_size=2, test_size=1)
    assert len(splits) == 3
    for split in splits:
        train_times = [rows[i]["timestamp"] for i in split["train_indices"]]
        test_times = [rows[i]["timestamp"] for i in split["test_indices"]]
        assert max(train_times) < min(test_times)
    assert len(splits[1]["train_indices"]) > len(splits[0]["train_indices"])


def test_chronological_splits_reject_equal_boundary_timestamps():
    rows = [
        {"timestamp": "2025-01-01T00:00:00Z"},
        {"timestamp": "2025-01-02T00:00:00Z"},
        {"timestamp": "2025-01-02T00:00:00Z"},
    ]
    with pytest.raises(ValueError, match="strictly separated"):
        chronological_splits(rows, min_train_size=2, test_size=1)


def test_chronological_splits_require_timezone():
    with pytest.raises(ValueError, match="timezone"):
        chronological_splits([{"timestamp": "2025-01-01T00:00:00"}], min_train_size=1, test_size=1)


def test_probability_evaluation_reports_brier_log_loss_and_calibration():
    rows = [
        {"timestamp": "2025-01-01T00:00:00Z", "probabilities": {"yes": 0.8, "no": 0.2}, "actual": "yes"},
        {"timestamp": "2025-01-02T00:00:00Z", "probabilities": {"yes": 0.3, "no": 0.7}, "actual": "no"},
    ]
    result = evaluate_probability_records(rows, bins=5)
    assert result["forecasts_evaluated"] == 2
    assert result["mean_multiclass_brier_score"] == 0.13
    assert result["mean_log_loss"] > 0
    assert sum(item["count"] for item in result["top_label_calibration"]) == 2


def test_probability_evaluation_rejects_invalid_distributions():
    rows = [
        {"timestamp": "2025-01-01T00:00:00Z", "probabilities": {"yes": 0.8, "no": 0.8}, "actual": "yes"},
    ]
    with pytest.raises(ValueError, match="sum to 1"):
        evaluate_probability_records(rows)


def test_probability_evaluation_rejects_inconsistent_classes():
    rows = [
        {"timestamp": "2025-01-01T00:00:00Z", "probabilities": {"yes": 0.8, "no": 0.2}, "actual": "yes"},
        {"timestamp": "2025-01-02T00:00:00Z", "probabilities": {"win": 0.8, "lose": 0.2}, "actual": "win"},
    ]
    with pytest.raises(ValueError, match="same outcome classes"):
        evaluate_probability_records(rows)
