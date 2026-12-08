import math
import pytest
from verum_intelligence.forecasting.football import FootballInputs, forecast_football
from verum_intelligence.forecasting.racing import forecast_race

def test_football_probabilities_are_normalized():
    result = forecast_football(FootballInputs(1.1,0.9,0.95,1.05,1.35,1.08)); p=result["probabilities"]
    assert set(p)=={"home_win","draw","away_win"}; assert math.isclose(sum(p.values()),1.0,abs_tol=1e-5); assert result["expected_goals"]["home"]>0

def test_football_rejects_invalid_input():
    with pytest.raises(ValueError): forecast_football(FootballInputs(1,1,1,1,-1,1))

def test_racing_probabilities_are_normalized_and_ranked():
    result=forecast_race([{"name":"A","rating":90},{"name":"B","rating":80},{"name":"C","rating":75}]); rows=result["participants"]
    assert rows[0]["participant"]=="A"; assert math.isclose(sum(x["win_probability"] for x in rows),1.0,abs_tol=1e-5)

def test_racing_rejects_duplicate_names():
    with pytest.raises(ValueError): forecast_race([{"name":"Runner","rating":90},{"name":"Runner","rating":80}])

def test_multiclass_brier_score():
    from verum_intelligence.forecasting.evaluation import multiclass_brier_score
    assert math.isclose(multiclass_brier_score({"home_win":0.6,"draw":0.25,"away_win":0.15},"home_win"),0.245,abs_tol=1e-9)

def test_brier_score_rejects_non_normalized_distribution():
    from verum_intelligence.forecasting.evaluation import multiclass_brier_score
    with pytest.raises(ValueError): multiclass_brier_score({"win":0.8,"lose":0.8},"win")
