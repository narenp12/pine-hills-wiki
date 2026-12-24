import assert from "node:assert/strict";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";

import { writeSitemap } from "../../zensical/sitemap.mjs";

test("every built page is listed once, and nothing else", () => {
  const dir = mkdtempSync(join(tmpdir(), "sitemap-"));
  try {
    writeFileSync(join(dir, "zensical.toml"), 'site_url = "https://example.test/wiki"  # note\n');
    for (const page of ["", "players", "players/a-j-brown", "assets"]) {
      mkdirSync(join(dir, "site", page), { recursive: true });
      if (page !== "assets") writeFileSync(join(dir, "site", page, "index.html"), "");
    }
    writeFileSync(join(dir, "site", "404.html"), "");
    writeFileSync(join(dir, "site", "assets", "app.js"), "");
    assert.equal(writeSitemap(dir), 3);
    const xml = readFileSync(join(dir, "site", "sitemap.xml"), "utf8");
    assert.deepEqual([...xml.matchAll(/<loc>(.*?)<\/loc>/g)].map((m) => m[1]), [
      "https://example.test/wiki/",
      "https://example.test/wiki/players/",
      "https://example.test/wiki/players/a-j-brown/",
    ]);
  } finally {
    rmSync(dir, { recursive: true });
  }
});
