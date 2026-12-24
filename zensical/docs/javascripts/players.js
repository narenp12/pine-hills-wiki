// Players index: a name search, and long lists cut to their first rows.
// Without JavaScript the page shows every row.

function playerKey(text) {
  return text.normalize("NFD").replace(/[^a-z0-9 ]/gi, "").toLowerCase();
}

// Every word typed must appear in the name: "aj brown" finds "A.J. Brown".
function playerMatches(name, query) {
  var key = playerKey(name).replace(/ /g, "");
  return playerKey(query).split(" ").every(function (word) { return key.includes(word); });
}

document$.subscribe(function () {
  var box = document.querySelector(".player-search");
  if (!box || box.childElementCount) return;
  var limit = Number(box.dataset.rows);

  var label = document.createElement("label");
  label.textContent = "Find a player";
  var input = document.createElement("input");
  input.type = "search";
  input.autocomplete = "off";
  label.appendChild(input);
  var status = document.createElement("p");
  status.setAttribute("role", "status");
  box.append(label, status);

  var lists = Array.from(document.querySelectorAll(".player-list"), function (element) {
    var body = element.querySelector("tbody");
    var button = document.createElement("button");
    button.type = "button";
    button.className = "md-button";
    element.appendChild(button);
    var list = {
      element: element, body: body, button: button, expanded: false,
      heading: element.previousElementSibling,
    };
    button.addEventListener("click", function () {
      list.expanded = !list.expanded;
      apply();
      if (!list.expanded) list.heading.scrollIntoView();
    });
    // Sorting a column reorders the rows, so the first ones are picked again.
    new MutationObserver(apply).observe(body, { childList: true });
    return list;
  });

  function apply() {
    var query = input.value.trim();
    var found = 0;
    lists.forEach(function (list) {
      var shown = 0;
      var rows = Array.from(list.body.rows);
      rows.forEach(function (row, index) {
        var show = query
          ? playerMatches(row.cells[0].textContent, query)
          : list.expanded || index < limit;
        row.hidden = !show;
        if (show) shown += 1;
      });
      found += shown;
      list.element.hidden = list.heading.hidden = shown === 0;
      list.button.hidden = Boolean(query) || rows.length <= limit;
      list.button.textContent = list.expanded ? "Show fewer" : "Show all " + rows.length;
      list.button.setAttribute("aria-expanded", String(list.expanded));
    });
    status.textContent = !query ? "" : found === 1 ? "1 player" : (found || "No") + " players";
  }

  input.addEventListener("input", apply);
  apply();
});
