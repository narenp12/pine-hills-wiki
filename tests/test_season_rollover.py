"""Yearly changes the generator handles without a code edit."""
import importlib.util
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT))
from scripts.generate import (
    apply_player_aliases,
    gen_home_stats,
    lore_needing_review,
    real_bracket,
)


def season(*players):
    rows = [{"name": name, "position": position} for name, position in players]
    return {"weeks": {"1": {"rosters": {"Team": {"players": rows}}}}}


def names(data):
    return [p["name"] for p in data["weeks"]["1"]["rosters"]["Team"]["players"]]


def test_a_dropped_suffix_is_folded_without_an_alias():
    seasons = {
        2025: season(("Brian Robinson", "RB")),
        2026: season(("Brian Robinson Jr.", "RB")),
    }
    apply_player_aliases(seasons, {})
    assert names(seasons[2025]) == ["Brian Robinson Jr."]


def test_namesakes_at_different_positions_stay_apart():
    seasons = {2025: season(("Sam Hill", "QB")), 2026: season(("Sam Hill Jr.", "WR"))}
    apply_player_aliases(seasons, {})
    assert names(seasons[2025]) == ["Sam Hill"]


def test_two_suffixed_spellings_are_not_guessed_between():
    seasons = {2025: season(("Al Fox", "RB"), ("Al Fox Jr.", "RB"), ("Al Fox III", "RB"))}
    apply_player_aliases(seasons, {})
    assert names(seasons[2025]) == ["Al Fox", "Al Fox Jr.", "Al Fox III"]


def test_lore_is_flagged_only_after_a_later_champion():
    bible = {"lore": {"checked_through": 2025, "curses": [
        {"title": "Claim", "story": "Never in eight seasons."},
        {"title": "Plain", "story": "It rained."},
    ]}}
    assert lore_needing_review(bible, {2024, 2025}) == []
    assert lore_needing_review(bible, {2025, 2026}) == ["Claim"]


def test_home_stats_count_only_seasons_with_games():
    played = {"standings": {"teams": [{"wins": 1}]}}
    unplayed = {"standings": {"teams": [{"wins": 0}]}}
    stats = "\n".join(gen_home_stats({2025: played, 2026: unplayed}, 12, 80))
    assert ">1<" in stats and "2025-2025" in stats and ">80<" in stats


def test_home_blocks_are_replaced_and_the_rest_is_kept():
    spec = importlib.util.spec_from_file_location("tr", ROOT / "zensical" / "transform.py")
    assert spec and spec.loader
    transform = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(transform)
    page = "Intro\n<!-- home-stats:start -->old<!-- home-stats:end -->\nOutro"
    fresh = "<!-- home-stats:start -->new<!-- home-stats:end -->"
    assert transform.inject_home_blocks(page, fresh) == page.replace("old", "new")


def test_an_unplayed_round_renders_as_tbd():
    games = [
        {"id": "W16G1", "round": "Semifinal", "advances_to": "W17G1", "teams": [
            {"name": "A", "score": 100.0, "is_winner": True},
            {"name": "B", "score": 90.0, "is_winner": False}]},
        {"id": "W17G1", "round": "Final", "teams": [], "advances_to": None},
    ]
    diagram = real_bracket({"games": games}, {})
    assert 'W17G1["TBD"]' in diagram
    assert "CHAMP" not in diagram
