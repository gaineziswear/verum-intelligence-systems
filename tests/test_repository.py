from pathlib import Path
import pytest
from verum_intelligence.storage.repository import ForecastRepository

def test_forecast_round_trip_and_outcome(tmp_path: Path):
    repo=ForecastRepository(tmp_path/"test.sqlite3"); saved=repo.save("event-1","football","model-1",{"x":1},{"p":0.5})
    assert saved["event_id"]=="event-1" and saved["forecast"]=={"p":0.5}
    updated=repo.record_outcome(saved["id"],{"result":"home_win"}); assert updated and updated["outcome"]=={"result":"home_win"}

def test_recorded_outcome_is_immutable(tmp_path: Path):
    repo=ForecastRepository(tmp_path/"immutable.sqlite3"); saved=repo.save("event-2","football","model-1",{},{}); repo.record_outcome(saved["id"],{"actual":"home_win"})
    with pytest.raises(ValueError,match="immutable"): repo.record_outcome(saved["id"],{"actual":"away_win"})
