---
title: Stat Search
icon: lucide/search
description: Query the league's matchups, rosters, team seasons and draft picks in the browser.
hide:
  - toc
---

# Stat Search

Ad hoc queries over six tables. Four are the capture itself: one row per team per
game, one per roster slot per week, one per team per season and one per draft
pick. Two are computed the same way the rest of the wiki computes them: every
[award](../awards.md) handed out, and every [Hall of Fame](../hall-of-fame.md)
inductee. The tables are downloaded and queried in the browser, so a query is
answered on the reader's own machine and nothing is sent anywhere.

!!! tip "Start from a preset"

    Pick a preset chip, then adjust filters. Click a column header to sort.
    Use Copy link to share the exact query.

The roster table carries one derived column, `swung`: the player started, their
team won that game outright, and they outscored the margin of victory, so taking
them out of the lineup flips the result. It is the measure four of the seven
awards rank by, and `sum(swung)` over any grouping reproduces their numbers.

<div id="phfl-query" data-query-base="../query/">
  <p>Stat Search runs in the browser and needs JavaScript enabled. The
  league's standing marks are on <a href="../records/index.md">Records</a>,
  and the postseason ones on <a href="../playoffs.md">Playoffs</a>.</p>
</div>

<script type="module" src="../javascripts/query.js"></script>
