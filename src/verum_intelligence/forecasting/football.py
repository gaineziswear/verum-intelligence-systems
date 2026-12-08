import math
from dataclasses import dataclass
MODEL_VERSION = "football-poisson-baseline-0.1.0"
MAX_GOALS = 10

@dataclass(frozen=True)
class FootballInputs:
    home_attack: float
    home_defence: float
    away_attack: float
    away_defence: float
    league_avg_goals_per_team: float
    home_advantage: float = 1.0

def _poisson_pmf(rate: float, goals: int) -> float:
    return math.exp(-rate) * rate**goals / math.factorial(goals)

def forecast_football(inputs: FootballInputs) -> dict:
    values = (inputs.home_attack, inputs.home_defence, inputs.away_attack, inputs.away_defence, inputs.league_avg_goals_per_team, inputs.home_advantage)
    if any(not math.isfinite(value) or value <= 0 for value in values): raise ValueError("All model inputs must be finite positive numbers.")
    home_rate = inputs.league_avg_goals_per_team * inputs.home_attack * inputs.away_defence * inputs.home_advantage
    away_rate = inputs.league_avg_goals_per_team * inputs.away_attack * inputs.home_defence
    home_pmf = [_poisson_pmf(home_rate, i) for i in range(MAX_GOALS + 1)]
    away_pmf = [_poisson_pmf(away_rate, i) for i in range(MAX_GOALS + 1)]
    home_win = draw = away_win = 0.0; scorelines = []
    for h, hp in enumerate(home_pmf):
        for a, ap in enumerate(away_pmf):
            probability = hp * ap; scorelines.append((probability, h, a))
            if h > a: home_win += probability
            elif h == a: draw += probability
            else: away_win += probability
    total = home_win + draw + away_win
    if total <= 0: raise ArithmeticError("The goal probability matrix collapsed to zero.")
    probabilities = {"home_win": home_win / total, "draw": draw / total, "away_win": away_win / total}
    top = [{"score": f"{h}-{a}", "probability": round(p / total, 6)} for p, h, a in sorted(scorelines, reverse=True)[:5]]
    return {"model_version": MODEL_VERSION, "expected_goals": {"home": round(home_rate, 4), "away": round(away_rate, 4)}, "probabilities": {k: round(v, 6) for k, v in probabilities.items()}, "top_scorelines": top, "limitations": ["Independent Poisson goals are a transparent baseline, not a production-grade team model.", "No lineup, injury, weather, schedule congestion, or market data are included.", "Input multipliers must be estimated from information available before kickoff."]}
