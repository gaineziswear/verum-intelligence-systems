from collections.abc import Mapping
import math
from typing import Any

def multiclass_brier_score(probabilities: Mapping[str, float], actual: str) -> float:
    if not probabilities or actual not in probabilities: raise ValueError("The actual outcome must be a class in the probability distribution.")
    values = [float(value) for value in probabilities.values()]
    if any(not math.isfinite(v) or v < 0 or v > 1 for v in values): raise ValueError("Probabilities must be finite numbers between 0 and 1.")
    if abs(sum(values) - 1.0) > 1e-4: raise ValueError("Forecast probabilities must sum to 1.")
    return sum((float(p) - (1.0 if label == actual else 0.0)) ** 2 for label, p in probabilities.items())

def score_resolved_forecasts(records: list[dict[str, Any]], domain: str | None = None) -> dict:
    scored, skipped = [], []
    for record in records:
        if domain and record.get("domain") != domain: continue
        outcome, forecast, kind = record.get("outcome") or {}, record.get("forecast") or {}, record.get("domain")
        try:
            if kind == "football": actual, probabilities = outcome["actual"], forecast["probabilities"]
            elif kind == "horse_racing":
                actual = outcome["winner"]; probabilities = {x["participant"]: x["win_probability"] for x in forecast["participants"]}
            else: skipped.append({"forecast_id": record.get("id"), "reason": "unsupported_domain"}); continue
            score = multiclass_brier_score(probabilities, actual)
            scored.append({"forecast_id": record["id"], "event_id": record["event_id"], "domain": kind, "model_version": record["model_version"], "brier_score": round(score, 6)})
        except (KeyError, TypeError, ValueError) as exc: skipped.append({"forecast_id": record.get("id"), "reason": str(exc)})
    return {"metric": "multiclass_brier_score", "interpretation": "Lower is better; 0 is perfect. Compare like-for-like domains and event populations. For racing, also segment by field size.", "forecasts_scored": len(scored), "forecasts_skipped": len(skipped), "mean_brier_score": round(sum(x["brier_score"] for x in scored) / len(scored), 6) if scored else None, "items": scored, "skipped": skipped}
