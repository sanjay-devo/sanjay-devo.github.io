#!/usr/bin/env python3
"""Rebuild index.html + sitemap.xml from every sanjay-devo repo with GitHub Pages live."""
import json, os, urllib.request, datetime, html
USER = "sanjay-devo"
SITE = f"https://{USER}.github.io"
hdr = {"Accept": "application/vnd.github+json", "User-Agent": "sitemap-bot"}
if os.environ.get("GH_TOKEN"):
    hdr["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
repos, page = [], 1
while True:
    req = urllib.request.Request(f"https://api.github.com/users/{USER}/repos?per_page=100&page={page}", headers=hdr)
    batch = json.load(urllib.request.urlopen(req))
    if not batch: break
    repos += batch; page += 1
live = sorted([r for r in repos if r.get("has_pages") and not r.get("private") and r["name"].lower() != f"{USER}.github.io"], key=lambda r: r["name"].lower())
def ok(url):
    try:
        return urllib.request.urlopen(urllib.request.Request(url, method="HEAD", headers={"User-Agent": "sitemap-bot"}), timeout=20).status == 200
    except Exception:
        return False
items = [(r, f"{SITE}/{r['name']}/") for r in live]
items = [(r, u) for r, u in items if ok(u)]
today = datetime.date.today().isoformat()
def lastmod(r):
    return (r.get("pushed_at") or today)[:10]
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">', f"  <url><loc>{SITE}/</loc></url>"]
sm += [f"  <url><loc>{u}</loc><lastmod>{lastmod(r)}</lastmod></url>" for r, u in items]
sm.append("</urlset>")
open("sitemap.xml", "w").write("\n".join(sm) + "\n")
lis = "\n".join(f'      <li><a href="/{html.escape(r["name"])}/">{html.escape(r["name"].replace("-", " ").replace("_", " "))}</a>' + (f' &mdash; {html.escape(r["description"])}' if r.get("description") else "") + "</li>" for r, _ in items)
open("index.html", "w").write(f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sanjay Vaishya (sanjay-devo) - Projects</title>
<meta name="description" content="Live web projects by Sanjay Vaishya (sanjay-devo), India Cyber Cafe.">
<link rel="canonical" href="{SITE}/">
<style>body{{font-family:system-ui,sans-serif;max-width:760px;margin:40px auto;padding:0 16px;line-height:1.6}}a{{color:#1a73e8}}</style>
</head><body>
  <h1>Sanjay Vaishya &mdash; Projects</h1>
  <p>Live web projects by <a href="https://github.com/{USER}">{USER}</a>.</p>
  <ul>
{lis}
  </ul>
</body></html>
''')
print(f"{len(items)} live pages")
