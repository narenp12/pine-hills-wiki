"""The per-season results pages, and ranks in a season still being played."""
import pathlib
import sys

import pytest

sys.path.append(str(pathlib.Path(__file__).resolve().parent.parent))
from scripts.generate import (
    apply_derived_champions,
    build_game_log,
    gen_owner_page,
    gen_season,
    gen_season_results,
    load_bible,
    load_raw,
    standings_teams,
    weekly_standings,
)


def game(a, a_score, b, b_score):
    return {"teams": [
        {"name": a, "score": a_score, "is_winner": a_score > b_score},
        {"name": b, "score": b_score, "is_winner": b_score > a_score},
    ]}


SEASON = {
    "standings": {"teams": [
        {"name": "A", "wins": 1, "losses": 0, "rank": 1},
        {"name": "B", "wins": 0, "losses": 1, "rank": 2},
    ]},
    "matchups": {
        "1": [game("A", 90.0, "B", 100.0)],
        "2": [game("A", 80.0, "B", 80.0)],
        "3": [game("A", 120.0, "B", 70.0)],
        "4": [game("A", 99.5, "B", 101.0), game("C", 60.0, "D", 50.0)],
    },
    "bracket": {"games": [{"id": "W4G1", "week": 4, "round": "Final", **game("A", 99.5, "B", 101.0)}]},
}


def page(decided=True):
    return gen_season_results(2030, build_game_log({2030: SEASON}, {}), decided)


def test_the_winner_is_listed_first():
    assert "| [[B]] | 100.00 - 90.00 | [[A]] | 10.00 |" in page()


def test_a_tie_is_marked_and_counted():
    assert "| [[A]] | 80.00 - 80.00 | [[B]] | 0.00 (tie) |" in page()
    assert "| [[A]] | 1-1-1 | 2 | 2 | 1 |" in page()


def test_postseason_games_name_their_round():
    assert "| Final | [[B]] | 101.00 - 99.50 | [[A]] | 1.50 |" in page()
    assert "| Consolation | [[C]] | 60.00 - 50.00 | [[D]] | 10.00 |" in page()


def test_newest_week_leads_only_while_the_season_runs():
    done, running = page(True), page(False)
    assert done.index("### Week 1") < done.index("### Week 4")
    assert running.index("### Week 4") < running.index("### Week 3") < running.index("### Week 1")


def test_no_games_means_no_page_and_no_link():
    assert gen_season_results(2030, [], False) == ""
    assert "2030 Results" not in gen_season(2030, {"standings": SEASON["standings"]}, {}, {})


def test_an_unfinished_season_has_ranks_not_finishes():
    running = gen_season(2030, SEASON, {}, {})
    assert "## Standings" in running and "| Rank |" in running
    assert "Final Standings" not in running and "Finish" not in running
    done = gen_season(2030, SEASON, {"champions": {2030: {"champion": "B"}}}, {})
    assert "## Final Standings" in done and "| Finish |" in done


def test_an_unfinished_season_is_never_a_best_finish():
    record = {
        "teams": {"T": {"name": "T", "years": [2029, 2030], "wins": 2, "losses": 2}},
        "years": [2029, 2030], "wins": 2, "losses": 2, "wpct": 0.5, "pf": 1.0, "pa": 1.0,
        "titles": [], "playoff_appears": 1, "seasons_count": 2,
        "finishes": [(1, 2030), (4, 2029)],
        "rows": [(2029, "T", "T", 1, 1, 4, True), (2030, "T", "T", 1, 1, 1, True)],
    }
    out = gen_owner_page("O", record, 2030, {}, {}, {2029})
    assert "**Best Finish:** 4 (2029)" in out
    assert "| 2030 | T | 1-1 | — | Yes |" in out


SEASONS = load_raw()
BIBLE = apply_derived_champions(load_bible(), SEASONS)
LOG = build_game_log(SEASONS, BIBLE)


@pytest.mark.parametrize("year", sorted(SEASONS))
def test_every_captured_game_is_listed_once(year):
    games = [row for row in LOG if row["year"] == year]
    captured = sum(len(week) for week in (SEASONS[year].get("matchups") or {}).values())
    out = gen_season_results(year, games, True)
    listed = [line for line in out.splitlines() if line.count(".") >= 3 and " - " in line]
    assert len(listed) == len(games) // 2 == captured


@pytest.mark.parametrize("year", sorted(SEASONS))
def test_weekly_records_add_up_to_the_official_standings(year):
    if not SEASONS[year].get("matchups"):
        pytest.skip("no games played")
    computed = weekly_standings([row for row in LOG if row["year"] == year])
    official = {
        t["name"]: (int(t["wins"]), int(t["losses"])) for t in standings_teams(SEASONS[year])
    }
    assert {n: t["record"][:2] for n, t in computed.items()} == official
