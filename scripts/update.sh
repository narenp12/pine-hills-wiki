#!/usr/bin/env bash
# Update the wiki: capture Sleeper -> rebuild every page -> run the tests.
# Publishes nothing. See MAINTAINING.md.
set -euo pipefail
cd "$(dirname "$0")/.."

for tool in cargo uv node; do
  if ! command -v "$tool" >/dev/null; then
    echo "!! $tool is not installed. See MAINTAINING.md, First-time setup." >&2
    exit 1
  fi
done
trap 'echo "!! Update failed. Nothing was published. See MAINTAINING.md, If something fails." >&2' ERR

echo ">> 1/3 capturing the season from Sleeper"
(cd scraper && cargo run --quiet --locked -- --sleeper-league --out ../raw)

echo ">> 2/3 rebuilding the site"
node zensical/build.mjs

echo ">> 3/3 running the tests"
uv run pytest -q
node --test tests/js/*.test.mjs

echo ">> Done. Lines starting with '!' above need a look."
echo ">> Preview: cd zensical && uv run zensical serve"
echo ">> Publish: commit raw/ and zensical/docs/, then push to main."
