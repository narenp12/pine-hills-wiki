// Writes site/sitemap.xml from the built pages. Zensical's own lists only the
// pages in `nav`, which leaves out every player, owner and season page.
import { readFileSync, readdirSync, writeFileSync } from "node:fs";
import { join, sep } from "node:path";

export function pageUrls(siteDir, siteUrl) {
  const base = siteUrl.replace(/\/*$/, "/");
  return readdirSync(siteDir, { recursive: true })
    .map((file) => file.split(sep).join("/"))
    .filter((file) => file === "index.html" || file.endsWith("/index.html"))
    .map((file) => base + encodeURI(file.slice(0, -"index.html".length)))
    .sort();
}

export function sitemapXml(urls) {
  const escaped = urls.map((url) => url.replaceAll("&", "&amp;"));
  return (
    '<?xml version="1.0" encoding="UTF-8"?>\n' +
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    escaped.map((url) => `  <url><loc>${url}</loc></url>\n`).join("") +
    "</urlset>\n"
  );
}

/** Returns the number of pages listed. `dir` holds zensical.toml and site/. */
export function writeSitemap(dir) {
  const config = readFileSync(join(dir, "zensical.toml"), "utf8");
  const siteUrl = /^site_url\s*=\s*"([^"]+)"/m.exec(config)[1];
  const urls = pageUrls(join(dir, "site"), siteUrl);
  writeFileSync(join(dir, "site", "sitemap.xml"), sitemapXml(urls));
  return urls.length;
}
