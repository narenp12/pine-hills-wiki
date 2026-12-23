# Pine Hills Fantasy League Wiki

A wiki for the Pine Hills Fantasy League, founded in 2018. The pages are generated from league data in `raw/*.json` and a hand-edited file, `raw/bible.yaml`, and built with [Zensical](https://zensical.org).

Live site: https://narenp12.github.io/pine-hills-wiki/

## Data rules

- Nothing is guessed. Missing facts print as `_TBD_`, and questions that do not apply print as `_NA_`.
- Regular-season and postseason records are kept apart. Rivalry tables are the exception and count every meeting.
- Career records and titles belong to the manager. Single-game and single-season records name the team.
- Tied records list every holder. The first row is labelled with the count, such as `Most Weeks Rostered (6-way tie)`.
- Averages need a minimum of one regular season (11 games) or one bracket run (3 games), and print the number of games.
- A tied game counts as half a win. Yahoo leaves ties out of its standings, so they are read from the weekly scores.
- Playoff teams are read from each season's bracket, because the field has varied from six to eight.
- Blowouts are games decided by 80 points or more, about 3% of games. Nailbiters are decided by 1 point or less, about 4%. The limits are `BLOWOUT_MARGIN` and `NAILBITER_MARGIN` in `generate.py`.

## Sections

| Section | Contents |
|---------|----------|
| Home | League summary and the champions-by-year table |
| Seasons | Per year: standings, playoff bracket, awards and rosters, plus a page of weekly results |
| Teams | Every team name used in the league, and the manager behind it |
| Owners | One page per manager: career totals across every franchise they have run |
| Players | One page per player ever rostered: team history, draft history, awards |
| Records | Regular season only: single-season and single-game leaders by franchise, career records by manager, and a player book keyed to the player |
| Awards | Every computed award by season, each Team of the Season, and career leaders |
| Luck | Actual wins against expected wins, by manager and season |
| Draft History | One draft board per year, with the wins-swung leader of each draft class |
| Playoffs | The postseason record book: format, field by year, championships, playoff and Finals records, career playoff leaders, per-manager ledger |
| Champions | List of champions, runners-up, top seeds, and Finals MVPs |
| Lore | Community-contributed incidents and curses, from the bible |
| History | The league's eras and the platforms it has run on |

## Project layout

- `raw/` - source data: JSON season files and `bible.yaml`. **Committed**, so the pipeline runs from a plain checkout without the scraper.
- `scraper/` - Rust capture tool that writes `raw/<year>.json` from Sleeper (2026 on) or Yahoo (2018-2025).
- `scripts/` - Python generation pipeline:
  - `generate.py` loads the season JSON and the bible, computes franchise and owner aggregates, and emits Markdown into `zensical/.stage/`.
  - `extract.py` is the Yahoo extraction toolkit; `import_export.py` adapts Fantasy Helper CSV/JSON exports into the canonical `raw/<year>.json`.
  - `make_social_card.py` renders the Open Graph card at `assets/images/social-card.png`.
- `zensical/` - the site:
  - `build.mjs` is the entry point for the whole pipeline.
  - `transform.py` resolves `[[wikilinks]]`, injects the Wikipedia-style infoboxes, and writes the final Markdown to `zensical/docs/`.
  - `zensical.toml` holds the nav, theme, and feature config.
  - `docs/` is the committed site source (Markdown, `stylesheets/`, `javascripts/`, `assets/`).
  - `site/` is the built HTML. Gitignored.
- `tests/` - pytest suite over the generator and transform helpers.

Generated pages under `zensical/docs/` are committed, which makes page changes visible in a diff. After changing `raw/` or `scripts/`, rebuild and commit the result.

## Development workflow

```bash
uv sync --group dev
```

```bash
node zensical/build.mjs
```

This runs the whole pipeline: `generate.py` -> `zensical/.stage`, `transform.py` -> `zensical/docs`, then `zensical build --clean` -> `zensical/site`. With no JSON in `raw/`, it builds from the committed Markdown.

To run a stage on its own:

```bash
uv run python scripts/generate.py && uv run python zensical/transform.py
```

To preview with live reload (`zensical.toml` sets `dev_addr` to `localhost:7860`):

```bash
cd zensical && uv run zensical serve
```

The built HTML is in `zensical/site`.

## Tests

```bash
uv run pytest -q
```

Covers franchise aggregation, season and root-index rendering, champion fallbacks, bible parse errors, owner name merging and career aggregation, team-image path resolution, infobox injection, and the matchup layer (phase splitting, head-to-head, streaks, single-game records, bracket-derived playoff membership).

`tests/test_edit_actions.py` builds the site to check the rendered page actions, which takes about eight seconds.

For a coverage report over `scripts/` and `zensical/transform.py`:

```bash
uv run pytest --cov -q
```

Coverage roughly doubles the run time, so it is off by default.

## Adding new data

Run `./scripts/update.sh`. [MAINTAINING.md](MAINTAINING.md) covers weekly updates, the end of a season and starting a new one. By hand:

1. **Update the league bible** (`raw/bible.yaml`) with franchise aliases, owner aliases, franchise notes, team images, or lore. Champions and owners are derived from the data and must not be hand-edited.
2. **Add new season JSON** (`raw/<year>.json`) - the generator ingests every file it finds.
3. **Re-run** `node zensical/build.mjs` and commit the regenerated `zensical/docs/`.

### Team images

Team images are added by hand:

1. Drop the file in `zensical/docs/assets/teams/`.
2. Map it to the team in the bible's `team_images` block, by file name:

   ```yaml
   team_images:
     "Roger That": roger-that.png
   ```

   A docs-relative path or an absolute `https://` URL works too.
3. Re-run the pipeline. The image heads that team's infobox and appears as a thumbnail in the Teams and Owners tables. Teams without an entry have no image.

### Owners

Every manager gets a page under `owners/` with career totals across all their team names.

Names that differ only in case merge automatically. Other spellings go under `owner_aliases` in the bible. The name on the left becomes the page title:

```yaml
owner_aliases:
  Lokesh: [lokesh, Loki]
```

### Players

Every player drafted or rostered gets a page under `players/`, with one row per team per season. Weeks includes weeks on the bench. Lineup points do not include points scored on the bench.

Draft boards have no position column, so positions are filled in from rosters. A player who was drafted and cut before the first captured roster needs an entry under `player_positions`, with its source. Use Yahoo's positions (`QB`, `RB`, `WR`, `TE`, `K`, `DEF`):

```yaml
player_positions:
  "Doug Baldwin": WR
```

An entry here only fills a blank. It never replaces a position in the data.

### Awards

Definitions are on the [Awards](https://narenp12.github.io/pine-hills-wiki/awards/) page. Details that affect the code:

- **Wins swung** counts wins in which a player started and outscored the margin of victory. It decides the MVP, Newcomer of the Year, Undrafted Player of the Year and Team of the Season.
- **Finals MVP** needs a captured Final. Without one, the award is blank.
- **Team of the Season** uses the lineup most teams started that year. Fixed slots fill first, then the flex.
- **Undrafted Player of the Year** needs a captured draft.
- **Newcomer of the Year** prints `_NA_` for the first season. It is not a rookie award: the data has no NFL debut years.
- Career leaderboards are printed only for awards somebody has won twice.
- A slot is marked `(N-way tie)` only when more players tie than the slot has places.

### Eras and league history

`history.md` is generated from the bible's `eras` block, one entry per platform:

```yaml
eras:
  - name: Pine Hills
    platform: Yahoo Fantasy Football
    first_season: 2018
    last_season: 2025
    captured: true
  - name: Pine Hills V2
    platform: Sleeper
    first_season: 2026
    captured: true
```

Leave out `last_season` while an era is still running. The page counts the seasons present in `raw/`.

`scripts/update.sh` captures Sleeper seasons (2026 on) from its public API. A season in progress has rosters and results; its champion and awards appear after the final.

### Lore

`lore.md` is generated from the bible's `lore` block. Each entry becomes a collapsible box:

```yaml
lore:
  incidents:
    - year: 2022
      title: The Vetoed Trade
      involved: ["Roger That", "Save Me"]
      story: |
        What happened, and why it is still brought up.
  curses:
    - title: The Kicker Curse
      involved: ["Stroud Boys"]
      story: Every kicker they start goes cold the same week.
```

`title` and `story` are printed; `year` and `involved` are optional, and names in `involved` become links to that team or manager page.

## Design & style

- **Prose** follows the style rules in [CONTRIBUTING.md](CONTRIBUTING.md#style).
- **Dashes** are plain hyphens. `generate.py` and `transform.py` replace em and en dashes in generated pages.
- **Fonts** load through `extra_css` with `display=swap`. The theme's `font` key is off because it uses `display=fallback`, which hides text while the font loads.
- **Colors**: pine green accent, gold for champions, light and dark schemes. Spacing and radius variables are at the top of `zensical.css`.
- **Infoboxes** are built by `transform.py` from the `**Label:**` lines the generator writes.
- **Icons**: section pages set a Lucide icon in front matter. Players uses `material/football`, because Lucide has no American football.
- **Sorting**: `tablesort.js` skips tables with blank label cells, which would separate tied holders from their label.
- **Long lists** in a table cell fold into a `<details>` element.
- **Raw HTML** blocks need the `markdown` attribute for Markdown inside them to render.

## Deploy

`.github/workflows/deploy.yml` builds on every push to `main` (and on manual dispatch): it runs `node zensical/build.mjs` and publishes `zensical/site` straight to GitHub Pages via `actions/deploy-pages`. There is no `gh-pages` branch.

---

Contributions are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md).
