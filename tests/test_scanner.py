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


def test_find_arbs():
    def book(k, a, b):
        return {"key": k, "title": k, "markets": [{"key": "h2h", "outcomes": [
            {"name": "A", "price": a}, {"name": "B", "price": b}]}]}
    ev = {"id": "2", "sport_title": "X", "home_team": "A", "away_team": "B",
          "commence_time": "2099-01-01T00:00:00Z", "bookmakers": [book("b1", 2.10, 1.80), book("b2", 1.80, 2.10)]}
    r = s.find_arbs([ev])
    assert len(r) == 1 and abs(r[0]["profit"] - 0.05) < 1e-9
    assert abs(sum(l["stake"] for l in r[0]["legs"]) - 100) < 0.02
    assert "SUREBET" in s.format_arb(r[0])


def test_mode_ok():
    assert s.mode_ok({"live": True}, "live") and not s.mode_ok({"live": False}, "live")
    assert s.mode_ok({"live": False}, "pre") and s.mode_ok({"live": True}, "all")


def test_find_tips():
    ev = {"id": "3", "sport_title": "X", "home_team": "A", "away_team": "B",
          "commence_time": "2099-01-01T00:00:00Z", "bookmakers": [
        {"key": "pinnacle", "title": "Pinnacle", "markets": [{"key": "h2h", "outcomes": [
            {"name": "A", "price": 1.40}, {"name": "B", "price": 3.20}]}]},
        {"key": "bk", "title": "BK", "markets": [{"key": "h2h", "outcomes": [
            {"name": "A", "price": 1.45}, {"name": "B", "price": 2.9}]}]}]}
    r = s.find_tips([ev])
    assert len(r) == 1 and r[0]["pick"] == "A" and r[0]["true_p"] > 0.6
    assert "TIP" in s.format_tip(r[0])


def test_find_tips_live():
    ev = {"id": "4", "sport_title": "X", "home_team": "A", "away_team": "B",
          "commence_time": "2000-01-01T00:00:00Z", "bookmakers": [
        {"key": "pinnacle", "title": "Pinnacle", "markets": [{"key": "h2h", "outcomes": [
            {"name": "A", "price": 1.40}, {"name": "B", "price": 3.20}]}]},
        {"key": "bk", "title": "BK", "markets": [{"key": "h2h", "outcomes": [
            {"name": "A", "price": 1.45}, {"name": "B", "price": 2.9}]}]}]}
    assert len(s.find_tips([ev], live=True)) == 1 and not s.find_tips([ev])


def test_express():
    tips = [{"id": f"t{i}", "match": f"M{i}", "pick": "A", "book": "BK", "odds": 1.5, "true_p": 0.7 - i * 0.01} for i in range(4)]
    x = s.build_express(tips)
    assert len(x["legs"]) == 3 and abs(x["odds"] - 1.5 ** 3) < 1e-9
    assert "EXPRESS" in s.format_express(x) and s.build_express(tips[:1]) is None
