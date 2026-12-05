import scanner as s


def test_remove_vig_sums_to_one():
    p = s.remove_vig([1.909, 1.909])
    assert abs(sum(p) - 1) < 1e-9 and abs(p[0] - 0.5) < 1e-9


def test_kelly_quarter():
    # p=0.55, odds=2.0 -> full Kelly 10%, quarter 2.5%
    assert s.kelly_stake(0.55, 2.0, 1000, 0.25, 0.05) == 25.0
    assert s.kelly_stake(0.45, 2.0, 1000, 0.25, 0.05) == 0.0


def test_find_values():
    ev = {"id": "1", "sport_title": "X", "home_team": "A", "away_team": "B",
          "commence_time": "2099-01-01T00:00:00Z", "bookmakers": [
        {"key": "pinnacle", "title": "Pinnacle", "markets": [{"key": "h2h", "outcomes": [
            {"name": "A", "price": 1.95}, {"name": "B", "price": 1.95}]}]},
        {"key": "bk", "title": "BK", "markets": [{"key": "h2h", "outcomes": [
            {"name": "A", "price": 2.10}, {"name": "B", "price": 1.80}]}]}]}
    r = s.find_values([ev])
    assert len(r) == 1 and r[0]["pick"] == "A" and abs(r[0]["value"] - 0.05) < 1e-9
    assert "VALUE BET" in s.format_alert(r[0])
