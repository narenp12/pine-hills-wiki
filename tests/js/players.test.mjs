import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";

const context = { document$: { subscribe() {} } };
vm.runInNewContext(
  readFileSync(new URL("../../zensical/docs/javascripts/players.js", import.meta.url), "utf8"),
  context,
);
const { playerMatches } = context;

test("punctuation and case do not matter", () => {
  assert.ok(playerMatches("A.J. Brown", "aj brown"));
  assert.ok(playerMatches("Ja'Marr Chase", "JAMARR"));
  assert.ok(playerMatches("Amon-Ra St. Brown", "amon-ra"));
});

test("every word must match, in any order", () => {
  assert.ok(playerMatches("Josh Allen", "allen josh"));
  assert.ok(!playerMatches("Josh Allen", "josh jacobs"));
});
