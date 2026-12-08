import math
MODEL_VERSION = "racing-rating-softmax-0.1.0"

def forecast_race(participants: list[dict], temperature: float = 8.0) -> dict:
    if len(participants) < 2: raise ValueError("A race needs at least two participants.")
    if not math.isfinite(temperature) or temperature <= 0: raise ValueError("Temperature must be a finite positive number.")
    names = [str(item.get("name", "")).strip() for item in participants]
    ratings = [float(item.get("rating", float("nan"))) for item in participants]
    if any(not name for name in names): raise ValueError("Every participant must have a name.")
    if len(set(names)) != len(names): raise ValueError("Participant names must be unique within a race.")
    if any(not math.isfinite(rating) for rating in ratings): raise ValueError("Participant ratings must be finite numbers.")
    maximum = max(ratings); weights = [math.exp((rating - maximum) / temperature) for rating in ratings]; total = sum(weights)
    ranked = sorted(({"participant": name, "rating": rating, "win_probability": round(weight / total, 6)} for name, rating, weight in zip(names, ratings, weights)), key=lambda item: item["win_probability"], reverse=True)
    return {"model_version": MODEL_VERSION, "participants": ranked, "limitations": ["This is a rating-to-probability baseline, not a race-specific trained model.", "Ratings must be comparable and generated without using post-race information.", "Track, distance, going, draw, jockey, trainer, pace, and late scratches are not modeled."]}
