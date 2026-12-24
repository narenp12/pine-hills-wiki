# Maintaining the wiki

One command captures the season, rebuilds every page and runs the tests:

```bash
./scripts/update.sh
```

It publishes nothing. To publish, commit `raw/` and `zensical/docs/` and push to
`main`, with GitButler or any Git app. GitHub then rebuilds and deploys the site.

## When to run it

| When | What to do |
|------|------------|
| During the season | Run it on a Wednesday or later. The previous week is captured once Sleeper moves to the next one. Skipped weeks are filled in on the next run. |
| After the final | Run it the same way. The champion, awards, final ranks and Hall of Fame class appear on their own. Then do **End of season** below. |
| Before a new season | Do **New season** below. |

## End of season

The build lists the lore entries that make all-time claims ("never", "in eight
seasons"). For each one:

1. Check it against the new season and edit it in `raw/bible.yaml` if needed.
2. Set `checked_through` under `lore:` to the season just finished.
3. Run `./scripts/update.sh` again.

The warning does not block a deploy.

## New season

Sleeper gives the league a new id every year. Run the old season one last time
before adding the new id: only the newest season is captured.

1. Open the new league at sleeper.com. The id is the number in the address:
   `sleeper.com/leagues/<ID>`.
2. Add a line under `[sleeper.league_ids]` in `scraper/selectors.toml`, keeping
   the old ones:

   ```toml
   2026 = "1393689200049537024"
   2027 = "<ID>"
   ```

3. If someone new joined, add them under `owner_aliases` in `raw/bible.yaml`:
   `Name: [their_sleeper_handle]`. If a returning manager changed handle, add the
   new handle to their existing line. Without it the wiki shows the handle as a
   separate person.
4. Run `./scripts/update.sh`.

## If something fails

Nothing is published until you push, so a failed update is safe to leave. To drop
it, discard the changes to `raw/` and `zensical/docs/` in GitButler or your Git
app.

| Message | Fix |
|---------|-----|
| `is not installed` | See **First-time setup**. |
| `GET https://api.sleeper.app/... -> HTTP` or a network error | Sleeper is down or you are offline. Run it again later. |
| `Sleeper has no league` or `but Sleeper says` | The id or year in `scraper/selectors.toml` is wrong. |
| `! lore entry ... names ...` | A name under `involved` in `raw/bible.yaml` is misspelled. |
| A YAML error | Undo the last edit to `raw/bible.yaml`; indentation matters. |
| A failed test naming a season or team | The capture is incomplete or inconsistent. Run it again; if it repeats, do not push. |

If a pushed update fails to deploy, the live site keeps its last good version. The
error is in the repository's **Actions** tab.

## First-time setup

Install [uv](https://docs.astral.sh/uv/), [Node.js](https://nodejs.org/) 22 or
newer, and [Rust](https://rustup.rs/). Then, in the repository:

```bash
uv sync --group dev
./scripts/update.sh
```

The first run compiles the capture tool and takes several minutes. Its build
files, in `scraper/target/`, take several GB and can be deleted at any time.

## Everything else

- Lore, owner names, team images: `raw/bible.yaml`. See
  [CONTRIBUTING.md](CONTRIBUTING.md).
- Pages under `zensical/docs/` are generated. Edits to them are overwritten,
  except the text of `index.md`.
- Charts are drawn by Chart.js, pinned in `zensical/docs/javascripts/charts.js`.
  It never needs updating; if it fails to load, the tables remain.
- Dependabot opens an occasional pull request for the GitHub Actions versions.
  Merging one runs a deploy.
