"""Schedule luck: actual wins against all-play expected wins."""
import pathlib
import sys

import pytest

sys.path.append(str(pathlib.Path(__file__).resolve().parent.parent))
from scripts.generate import (
    apply_derived_champions,
    build_game_log,
    build_luck,
    gen_luck_page,
    load_bible,
    load_raw,
    luck_str,
)


def game(a, a_score, b, b_score):
    return {"teams": [
        {"name": a, "score": a_score, "is_winner": a_score > b_score},
        {"name": b, "score": b_score, "is_winner": b_score > a_score},
    ]}


WEEK = [game("A", 100.0, "B", 90.0), game("C", 80.0, "D", 70.0)]


def luck_of(matchups, bracket=()):
    season = {"matchups": matchups, "bracket": {"games": list(bracket)}}
    return build_luck(build_game_log({2030: season}, {}), {"A": "Ann"})


def test_expected_wins_are_the_share_of_teams_outscored():
    careers = luck_of({"1": WEEK})["careers"]
    assert careers["Ann"]["luck"] == 0
    assert careers["B"]["luck"] == pytest.approx(-2 / 3)
    assert careers["C"]["luck"] == pytest.approx(2 / 3)


def test_near_misses_are_listed():
    luck = luck_of({"1": WEEK})
    assert [r["team"] for r in luck["unlucky"]] == ["B"]
    assert [r["team"] for r in luck["lucky"]] == ["C"]
    assert "| [[2030 Results#Week 1|2030 Wk 1]] | [[B]] | 90.00 - 100.00 | [[A]] |" in (
        gen_luck_page(luck)
    )


def test_a_tie_is_half_a_win_on_both_sides_of_the_sum():
    tied = luck_of({"1": [game("A", 90.0, "B", 90.0), game("C", 80.0, "D", 70.0)]})
    assert tied["careers"]["B"]["wins"] == 0.5
    assert tied["careers"]["B"]["expected"] == pytest.approx(2.5 / 3)


def test_playoff_games_are_excluded():
    final = {"id": "F", "week": 2, "round": "Final", **game("A", 50.0, "B", 60.0)}
    luck = luck_of({"1": WEEK, "2": [game("A", 50.0, "B", 60.0)]}, [final])
    assert luck["careers"]["Ann"]["games"] == 1


def test_a_season_is_listed_only_after_its_regular_season():
    assert luck_of({"1": WEEK})["seasons"] == {}
    final = {"id": "F", "week": 2, "round": "Final", **game("A", 50.0, "B", 60.0)}
    done = luck_of({"1": WEEK, "2": [game("A", 50.0, "B", 60.0)]}, [final])
    assert (2030, "B") in done["seasons"]


def test_zero_has_no_sign():
    assert [luck_str(v) for v in (-0.01, 0.0, 2.04, -7.81)] == ["0.0", "0.0", "+2.0", "-7.8"]


def test_league_luck_sums_to_zero():
    seasons = load_raw()
    bible = apply_derived_champions(load_bible(), seasons)
    luck = build_luck(build_game_log(seasons, bible), {})
    assert sum(e["luck"] for e in luck["careers"].values()) == pytest.approx(0)
