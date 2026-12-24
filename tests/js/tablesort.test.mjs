import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";

const context = {
  document$: { subscribe() {} },
  document: { createDocumentFragment: () => ({ rows: [], appendChild(row) { this.rows.push(row); } }) },
};
vm.runInNewContext(
  readFileSync(new URL("../../zensical/docs/javascripts/tablesort.js", import.meta.url), "utf8"),
  context,
);

function sorted(values, ascending) {
  const rows = values.map((text) => ({ cells: [{ textContent: text }] }));
  let result;
  const body = { rows, appendChild(fragment) { result = fragment.rows; } };
  context.sortTable({ tBodies: [body] }, 0, ascending);
  return result.map((row) => row.cells[0].textContent);
}

test("weeks sort by season and then week number", () => {
  assert.deepEqual(sorted(["2025 Wk 10", "2026 Wk 1", "2025 Wk 5 (playoffs)"], true), [
    "2025 Wk 5 (playoffs)", "2025 Wk 10", "2026 Wk 1",
  ]);
});

test("a dash sorts last in both directions and keeps the column numeric", () => {
  assert.deepEqual(sorted(["10-2", "-", "9-3"], true), ["9-3", "10-2", "-"]);
  assert.deepEqual(sorted(["9-3", "-", "10-2"], false), ["10-2", "9-3", "-"]);
});

test("text columns still sort as text", () => {
  assert.deepEqual(sorted(["b", "A", "c"], true), ["A", "b", "c"]);
});
