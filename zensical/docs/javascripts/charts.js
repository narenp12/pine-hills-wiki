// Draws the charts scripts/generate.py describes in data-chart attributes.
//
// Chart.js is fetched only on a page that has a chart. To upgrade it, change
// the version and the integrity hash together:
//   curl -s <url> | openssl dgst -sha384 -binary | openssl base64 -A
(function () {
  var CHART_JS = "https://cdn.jsdelivr.net/npm/chart.js@4.6.3/dist/chart.umd.min.js";
  var INTEGRITY = "sha384-15+MaZPOQzB6LgzespevqKOM2SRE6r5627BhWsFOtm0OQQS0adbw35Gsmt3mxPVE";

  var charts = [];
  var library = null;

  function loadLibrary() {
    if (!library) {
      library = new Promise(function (resolve, reject) {
        var script = document.createElement("script");
        script.src = CHART_JS;
        script.integrity = INTEGRITY;
        script.crossOrigin = "anonymous";
        script.onload = resolve;
        script.onerror = function () {
          library = null; // let the next page try again
          reject(new Error("Chart.js did not load"));
        };
        document.head.appendChild(script);
      });
    }
    return library;
  }

  function colors() {
    var style = getComputedStyle(document.body);
    var token = function (name) { return style.getPropertyValue(name).trim(); };
    return {
      ink: token("--wiki-ink"),
      muted: token("--wiki-muted"),
      border: token("--wiki-border"),
      gold: token("--wiki-gold"),
      accent: token("--md-accent-fg-color"),
      panel: token("--wiki-panel"),
    };
  }

  function ordinal(n) {
    var tens = n % 100;
    var suffix = tens > 10 && tens < 14 ? "th" : { 1: "st", 2: "nd", 3: "rd" }[n % 10] || "th";
    return n + suffix;
  }

  function fit(context, text, width) {
    if (context.measureText(text).width <= width) return text;
    while (text && context.measureText(text + "…").width > width) text = text.slice(0, -1);
    return text.trimEnd() + "…";
  }

  function font(context, bold) {
    context.font = (bold ? "700 " : "") + "12px " + getComputedStyle(document.body).fontFamily;
  }

  // Team names at the right-hand end of their lines, in place of a legend.
  function endLabels(c) {
    return {
      id: "endLabels",
      afterDatasetsDraw: function (chart) {
        var context = chart.ctx;
        context.save();
        context.textBaseline = "middle";
        chart.data.datasets.forEach(function (dataset, index) {
          var points = chart.getDatasetMeta(index).data;
          var last = points[points.length - 1];
          var on = chart.$active === index;
          font(context, on || dataset.champion);
          context.fillStyle = on ? c.accent : dataset.champion ? c.gold : c.ink;
          context.fillText(
            fit(context, dataset.label, chart.width - last.x - 10), last.x + 8, last.y
          );
        });
        context.restore();
      },
    };
  }

  function rankAxis(max, c) {
    return {
      reverse: true,
      min: 1,
      max: max,
      ticks: { stepSize: 1, autoSkip: max > 8, color: c.muted },
      grid: { color: c.border },
      border: { display: false },
    };
  }

  function tooltip(c, callbacks) {
    return {
      displayColors: false,
      backgroundColor: c.panel,
      borderColor: c.border,
      borderWidth: 1,
      titleColor: c.ink,
      bodyColor: c.ink,
      callbacks: callbacks,
    };
  }

  function ranksConfig(spec, c, box) {
    var context = document.createElement("canvas").getContext("2d");
    font(context, true);
    var longest = Math.max.apply(null, spec.teams.map(function (team) {
      return context.measureText(team.name).width;
    }));
    function paint(chart) {
      chart.data.datasets.forEach(function (dataset, index) {
        var on = chart.$active === index;
        dataset.borderColor = on ? c.accent : dataset.champion ? c.gold : c.muted + "80";
        dataset.borderWidth = on || dataset.champion ? 3 : 1.5;
        dataset.order = on ? 0 : dataset.champion ? 1 : 2;
      });
    }
    return {
      type: "line",
      data: {
        labels: spec.weeks,
        datasets: spec.teams.map(function (team) {
          return {
            label: team.name,
            data: team.ranks,
            champion: team.champion,
            borderColor: team.champion ? c.gold : c.muted + "80",
            borderWidth: team.champion ? 3 : 1.5,
            order: team.champion ? 1 : 2,
            pointRadius: 0,
            pointHitRadius: 12,
          };
        }),
      },
      options: {
        animation: false,
        maintainAspectRatio: false,
        clip: false,
        interaction: { mode: "nearest", intersect: false },
        layout: { padding: { top: 6, right: Math.min(longest + 14, box.clientWidth * 0.36) } },
        onHover: function (event, active, chart) {
          var index = active.length ? active[0].datasetIndex : null;
          if (chart.$active === index) return;
          chart.$active = index;
          paint(chart);
          chart.update("none");
        },
        scales: {
          x: {
            title: { display: true, text: "Week", color: c.muted },
            ticks: { color: c.muted, maxRotation: 0 },
            grid: { display: false },
          },
          y: rankAxis(spec.teams.length, c),
        },
        plugins: {
          legend: { display: false },
          tooltip: tooltip(c, {
            title: function (items) { return items[0].dataset.label; },
            label: function (item) { return "Week " + item.label + ": " + ordinal(item.parsed.y); },
          }),
        },
      },
      plugins: [endLabels(c)],
    };
  }

  function finishesConfig(spec, c) {
    var seasons = spec.seasons;
    var gold = function (yes, no) {
      return seasons.map(function (season) { return season.title ? yes : no; });
    };
    var lowest = Math.max.apply(null, seasons.map(function (season) {
      return season.of || season.finish || 1;
    }));
    return {
      type: "line",
      data: {
        labels: seasons.map(function (season) { return String(season.year); }),
        datasets: [{
          data: seasons.map(function (season) { return season.finish; }),
          borderColor: c.accent,
          borderWidth: 2,
          pointRadius: gold(7, 4),
          pointHoverRadius: gold(8, 6),
          pointBackgroundColor: gold(c.gold, c.accent),
          pointBorderColor: gold(c.gold, c.accent),
          pointHitRadius: 12,
        }],
      },
      options: {
        animation: false,
        maintainAspectRatio: false,
        clip: false,
        interaction: { mode: "nearest", axis: "x", intersect: false },
        layout: { padding: { top: 10, right: 12 } },
        scales: {
          x: { ticks: { color: c.muted, maxRotation: 0 }, grid: { display: false } },
          y: rankAxis(lowest, c),
        },
        plugins: {
          legend: { display: false },
          tooltip: tooltip(c, {
            title: function (items) {
              var season = seasons[items[0].dataIndex];
              return season.year + ": " + season.team;
            },
            label: function (item) {
              var season = seasons[item.dataIndex];
              return ordinal(season.finish) + (season.of ? " of " + season.of : "") +
                (season.title ? ", champion" : "");
            },
          }),
        },
      },
    };
  }

  var CONFIGS = { ranks: ranksConfig, finishes: finishesConfig };

  function draw() {
    charts.forEach(function (chart) { chart.destroy(); });
    charts = [];
    var c = colors();
    document.querySelectorAll(".ph-chart").forEach(function (box) {
      var spec = JSON.parse(box.dataset.chart);
      var canvas = document.createElement("canvas");
      box.replaceChildren(canvas);
      charts.push(new Chart(canvas, CONFIGS[spec.kind](spec, c, box)));
    });
  }

  function refresh() {
    var boxes = document.querySelectorAll(".ph-chart");
    if (!boxes.length) return;
    loadLibrary().then(draw).catch(function (error) {
      console.error("[charts]", error);
      boxes.forEach(function (box) { box.hidden = true; }); // the table remains
    });
  }

  document$.subscribe(refresh);
  // A canvas does not follow CSS variables, so a theme switch redraws it.
  new MutationObserver(function () {
    if (charts.length) draw();
  }).observe(document.body, { attributes: true, attributeFilter: ["data-md-color-scheme"] });
})();
