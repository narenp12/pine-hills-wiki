"""Head-to-Head: every manager's record against every other."""
import pathlib
import sys

import pytest

sys.path.append(str(pathlib.Path(__file__).resolve().parent.parent))
from scripts.generate import (
    apply_derived_champions,
    build_matchup_stats,
    build_owner_game_stats,
    build_owner_map,
    gen_head_to_head,
    head_to_head_pairs,
    load_bible,
    load_raw,
    record_str,
    rivalry_rows,
)


@pytest.fixture(scope="module")
def stats():
    seasons = load_raw()
    bible = apply_derived_champions(load_bible(), seasons)
    return build_owner_game_stats(
        seasons, build_owner_map(bible, seasons), build_matchup_stats(seasons, bible)
    )


def test_the_two_sides_of_a_pairing_mirror(stats):
    for owner, record in stats.items():
        for opponent, ours in record["head_to_head"].items():
            theirs = stats[opponent]["head_to_head"][owner]
            assert (ours["wins"], ours["losses"], ours["ties"]) == (
                theirs["losses"], theirs["wins"], theirs["ties"]
            )
            assert ours["playoff_wins"] == theirs["playoff_losses"]
            assert ours["pf"] == pytest.approx(theirs["pa"])


def test_each_pairing_is_listed_once_and_covers_every_game(stats):
    pairs = head_to_head_pairs(stats)
    assert len({frozenset(p[:2]) for p in pairs}) == len(pairs)
    met = {frozenset((o, other)) for o, r in stats.items() for other in r["head_to_head"]}
    assert len(met) == len(pairs)
    games = sum(p[2]["wins"] + p[2]["losses"] + p[2]["ties"] for p in pairs)
    assert games * 2 == sum(r["total_games"] for r in stats.values())


def test_last_meeting_is_the_latest(stats):
    for owner, record in stats.items():
        for opponent, ledger in record["head_to_head"].items():
            when = (ledger["last"]["year"], ledger["last"]["week"])
            other = stats[opponent]["head_to_head"][owner]["last"]
            assert when == (other["year"], other["week"])
            for meeting in (ledger["best"], ledger["closest"]):
                assert when >= (meeting["year"], meeting["week"])


def test_grid_matches_the_owner_pages(stats):
    active = ["Naren", "Lokesh", "Anish"]
    page = gen_head_to_head(stats, active)
    assert "| Manager | Anish | Lokesh | Naren |" in page
    ledger = stats["Naren"]["head_to_head"]
    records = {
        name: record_str(ledger[name]["wins"], ledger[name]["losses"], ledger[name]["ties"])
        for name in ("Anish", "Lokesh")
    }
    assert f"| [[Naren]] | {records['Anish']} | {records['Lokesh']} | - |" in page
    rivals = "\n".join(rivalry_rows(ledger))
    assert f"| [[Lokesh]] | {records['Lokesh']} |" in rivals
