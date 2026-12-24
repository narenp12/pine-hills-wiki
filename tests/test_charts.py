"""Chart data written into the results and owner pages."""
import html
import json
import pathlib
import re
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT))
from scripts.generate import (
    apply_derived_champions,
    build_matchup_stats,
    build_owner_aggregates,
    build_owner_map,
    champ_fields,
    chart_block,
    finish_chart,
    gen_season_results,
    load_bible,
    load_raw,
    standings_teams,
    weekly_standings,
)


def spec_of(page: str) -> dict:
    found = re.findall(r'data-chart="([^"]*)"', page)
    assert len(found) == 1
    return json.loads(html.unescape(found[0]))


@pytest.fixture(scope="module")
def league():
    seasons = load_raw()
    bible = apply_derived_champions(load_bible(), seasons)
    return seasons, bible, build_matchup_stats(seasons, bible)


def test_names_survive_the_attribute():
    spec = {"kind": "ranks", "teams": [{"name": "A \"b\" & c's <d>"}]}
    assert spec_of(chart_block('Say "hi"', spec)) == spec


def test_rank_chart_matches_the_table(league):
    seasons, bible, stats = league
    for year in seasons:
        games = [row for row in stats["log"] if row["year"] == year]
        champion = champ_fields(bible, year)[0]
        page = gen_season_results(year, games, True, champion)
        # A nested list would open with "[[", which transform.py reads as a link.
        assert "[[" not in re.search(r'data-chart="([^"]*)"', page).group(1)
        spec = spec_of(page)
        standings = weekly_standings(games)
        assert {t["name"] for t in spec["teams"]} == set(standings)
        for team in spec["teams"]:
            ranks = standings[team["name"]]["ranks"]
            assert team["ranks"] == [ranks[week] for week in spec["weeks"]]
        crowned = [t["name"] for t in spec["teams"] if t["champion"]]
        assert crowned == ([champion] if champion in standings else [])
        assert ("line is gold" in page) == bool(crowned)


def test_finish_chart_matches_the_season_log(league):
    seasons, bible, stats = league
    owners = build_owner_aggregates(
        seasons, bible, build_owner_map(bible, seasons), stats["playoff_teams"]
    )
    decided = {year for year in seasons if champ_fields(bible, year)[0] in {
        team["name"] for team in standings_teams(seasons[year])}}
    field = {year: len(standings_teams(seasons[year])) for year in seasons}
    for owner, record in owners.items():
        logged = {row[0]: row[5] for row in record["rows"] if row[0] in decided}
        chart = finish_chart(owner, record, decided, field)
        if len(logged) < 2:
            assert chart == ""
            continue
        points = spec_of(chart)["seasons"]
        assert {p["year"]: p["finish"] for p in points if p["finish"]} == logged
        assert [p["year"] for p in points if p.get("title")] == sorted(record["titles"])
        assert all(p["finish"] == 1 for p in points if p.get("title"))


def test_a_missed_season_is_a_gap():
    row = lambda year, rank: (year, "T", "T", 1, 1, rank, False)
    record = {"rows": [row(2020, 3), row(2022, 1), row(2023, 5)], "titles": [2022]}
    points = spec_of(finish_chart("O", record, {2020, 2021, 2022}, {}))["seasons"]
    assert [(p["year"], p["finish"]) for p in points] == [(2020, 3), (2021, None), (2022, 1)]


def test_the_library_is_pinned_and_checked():
    source = (ROOT / "zensical/docs/javascripts/charts.js").read_text()
    assert re.search(r"chart\.js@\d+\.\d+\.\d+/", source)
    assert "sha384-" in source
    assert '"javascripts/charts.js"' in (ROOT / "zensical/zensical.toml").read_text()
