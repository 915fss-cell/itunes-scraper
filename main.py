import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from threading import Lock
from typing import Literal
from urllib.parse import urlparse

import requests
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse

from countrydata import REGIONS
from worldwide_dashboard import WORLDWIDE_DASHBOARD_HTML

CHARTS = {
    "songs": "topsongs",
    "albums": "topalbums",
    "videos": "topmusicvideos",
}

app = FastAPI(title="iTunes Charts Worldwide")


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    return classic_charts()


@app.get("/classic-charts", response_class=HTMLResponse)
def classic_charts() -> str:
    return """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#101923">
  <meta name="description" content="Explore live iTunes Store charts from countries and regions around the world.">
  <title>iTunes Charts Worldwide</title>
  <style>
    :root { color-scheme: dark; font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: #101923; color: #f2f5f7; }
    * { box-sizing: border-box; }
    body { margin: 0; min-height: 100vh; background: #101923; color: #f2f5f7; }
    button, select { font: inherit; }
    .layout { display: grid; grid-template-columns: 300px minmax(0, 1fr); min-height: 100vh; }
    aside { padding: 2rem 1.5rem; background: #17232e; border-right: 1px solid #2c3944; }
    .eyebrow { color: #c3ed45; font-size: .76rem; font-weight: 750; letter-spacing: .17em; text-transform: uppercase; }
    label { display: block; margin: 1.5rem 0 .5rem; color: #aab7c1; font-size: .9rem; }
    select { width: 100%; padding: .8rem; border: 1px solid #46515a; border-radius: .55rem; background: #252a2d; color: #f2f5f7; }
    .hint { margin-top: 1.5rem; color: #aab7c1; font-size: .9rem; line-height: 1.55; }
    main { width: min(100%, 1320px); padding: 2.7rem clamp(1.5rem, 5vw, 5rem); }
    h1 { margin: .5rem 0 1rem; font-size: clamp(2.5rem, 6vw, 4.5rem); font-weight: 780; letter-spacing: -.065em; line-height: 1.02; }
    .intro { max-width: 650px; color: #aab7c1; font-size: 1.08rem; line-height: 1.55; }
    .tabs { display: flex; gap: 1.2rem; margin-top: 1.6rem; border-bottom: 1px solid #34414a; }
    .tab { padding: .7rem 0; border: 0; border-bottom: 2px solid transparent; background: none; color: #f2f5f7; cursor: pointer; }
    .tab[aria-selected="true"] { border-bottom-color: #c3ed45; color: #c3ed45; }
    .tab:focus-visible, select:focus-visible, a:focus-visible { outline: 2px solid #c3ed45; outline-offset: 3px; }
    .status { min-height: 2.5rem; padding-top: 1rem; color: #aab7c1; font-size: .9rem; }
    .chart-list { display: grid; }
    .chart-item { display: grid; grid-template-columns: 76px minmax(0, 1fr); gap: 1rem; align-items: center; padding: 1rem 0; border-top: 1px solid #34414a; }
    .artwork { width: 76px; height: 76px; border-radius: .5rem; object-fit: cover; background: #252a2d; }
    .rank { margin-right: .5rem; color: #c3ed45; font-variant-numeric: tabular-nums; font-weight: 750; }
    .title { color: #f2f5f7; font-weight: 650; line-height: 1.4; }
    .artist { margin-top: .3rem; color: #aab7c1; font-size: .9rem; line-height: 1.5; }
    .store-link { display: inline-block; margin-top: .55rem; color: #c3ed45; font-size: .9rem; text-decoration: none; }
    .store-link:hover { color: #f2f5f7; text-decoration: underline; }
    .error { color: #f2f5f7; }
    .site-header { border-bottom: 1px solid #2c3944; background: #17232e; }
    .site-header-inner { display: flex; align-items: center; justify-content: space-between; gap: 1rem; width: min(100% - 2rem, 1440px); min-height: 4.5rem; margin-inline: auto; }
    .site-brand { color: #f2f5f7; font-size: 1.05rem; font-weight: 750; letter-spacing: -.02em; text-decoration: none; white-space: nowrap; }
    .site-nav { display: flex; align-items: center; gap: 1.25rem; }
    .site-nav a { color: #aab7c1; font-size: .92rem; text-decoration: none; }
    .site-nav a[aria-current="page"] { color: #c3ed45; }
    .site-nav a:hover { color: #f2f5f7; }
    @media (max-width: 700px) {
      .layout { grid-template-columns: 1fr; }
      aside { padding: 1.25rem 1.25rem 1.5rem; border-right: 0; border-bottom: 1px solid #2c3944; }
      label { margin-top: 1rem; }
      .hint { margin-top: .8rem; }
      main { padding: 1.75rem 1.25rem; }
    }
    @media (prefers-reduced-motion: reduce) { *, *::before, *::after { scroll-behavior: auto !important; } }
  </style>
</head>
<body>
  <header class="site-header">
    <div class="site-header-inner">
      <a class="site-brand" href="/">iTunes Charts</a>
      <nav class="site-nav" aria-label="Main navigation">
        <a href="/" aria-current="page">Charts</a>
        <a href="/live-filter">Live filter</a>
      </nav>
    </div>
  </header>
  <div class="layout">
    <aside aria-label="Chart filters">
      <p class="eyebrow">Browse storefronts</p>
      <label for="region">Country or region</label>
      <select id="region" name="region" aria-label="Country or region"></select>
      <p class="hint">Charts are provided by Apple’s public iTunes RSS feeds.</p>
    </aside>
    <main>
      <p class="eyebrow">Worldwide · iTunes Store</p>
      <h1>The charts,<br>everywhere.</h1>
      <p class="intro">Explore what listeners are buying in <strong id="region-name">United States</strong>. Switch storefronts to see how the sound changes around the world.</p>
      <div class="tabs" role="tablist" aria-label="Chart type">
        <button class="tab" role="tab" aria-selected="true" data-chart="songs">Top songs</button>
        <button class="tab" role="tab" aria-selected="false" data-chart="albums">Top albums</button>
        <button class="tab" role="tab" aria-selected="false" data-chart="videos">Top music videos</button>
      </div>
      <p class="status" id="status" role="status" aria-live="polite">Loading charts…</p>
      <section class="chart-list" id="chart-list" aria-label="Chart entries"></section>
    </main>
  </div>
  <script>
    const regionSelect = document.querySelector("#region");
    const regionName = document.querySelector("#region-name");
    const chartList = document.querySelector("#chart-list");
    const status = document.querySelector("#status");
    let activeChart = "songs";

    function addText(parent, tag, className, text) {
      const element = document.createElement(tag);
      if (className) element.className = className;
      element.textContent = text;
      parent.append(element);
      return element;
    }

    function renderItems(items) {
      chartList.replaceChildren();
      for (const item of items) {
        const row = document.createElement("article");
        row.className = "chart-item";
        if (item.image) {
          const image = document.createElement("img");
          image.className = "artwork";
          image.src = item.image;
          image.alt = "";
          image.loading = "lazy";
          row.append(image);
        } else {
          const spacer = document.createElement("div");
          spacer.setAttribute("aria-hidden", "true");
          row.append(spacer);
        }
        const details = document.createElement("div");
        const line = document.createElement("div");
        addText(line, "span", "rank", `#${String(item.rank).padStart(2, "0")}`);
        addText(line, "span", "title", item.title);
        details.append(line);
        addText(details, "p", "artist", item.artist);
        if (item.link) {
          const link = document.createElement("a");
          link.className = "store-link";
          link.href = item.link;
          link.target = "_blank";
          link.rel = "noopener noreferrer";
          link.textContent = "Open in iTunes";
          details.append(link);
        }
        row.append(details);
        chartList.append(row);
      }
    }

    async function loadChart() {
      const region = regionSelect.value;
      regionName.textContent = regionSelect.options[regionSelect.selectedIndex]?.textContent || "selected region";
      status.className = "status";
      status.textContent = "Loading charts…";
      chartList.replaceChildren();
      const query = new URLSearchParams({ region, chart: activeChart, limit: "100" });
      try {
        const response = await fetch(`/api/chart?${query}`);
        const payload = await response.json();
        if (!response.ok) throw new Error(payload.detail || "Could not load the chart.");
        renderItems(payload.items);
        status.textContent = `${payload.items.length} entries · ${regionName.textContent} storefront`;
      } catch (error) {
        status.className = "status error";
        status.textContent = error.message || "Could not reach Apple’s chart feed. Please try again.";
      }
    }

    document.querySelectorAll("[data-chart]").forEach((button) => {
      button.addEventListener("click", () => {
        activeChart = button.dataset.chart;
        document.querySelectorAll("[data-chart]").forEach((tab) => tab.setAttribute("aria-selected", String(tab === button)));
        loadChart();
      });
    });
    regionSelect.addEventListener("change", loadChart);

    fetch("/api/regions")
      .then((response) => response.json())
      .then((data) => {
        for (const [name, code] of Object.entries(data.regions)) {
          const option = document.createElement("option");
          option.value = code;
          option.textContent = name;
          if (name === "United States") option.selected = true;
          regionSelect.append(option);
        }
        loadChart();
      })
      .catch(() => {
        status.className = "status error";
        status.textContent = "Could not load storefronts. Please refresh the page.";
      });
  </script>
</body>
</html>"""


@app.get("/live-filter", response_class=HTMLResponse)
def live_filter() -> str:
    return WORLDWIDE_DASHBOARD_HTML


@app.get("/api/regions")
def get_regions() -> dict[str, dict[str, str]]:
    return {"regions": REGIONS}


WORLDWIDE_CACHE_SECONDS = 300
_worldwide_cache: dict[str, tuple[float, list[dict[str, object]], int, int, str]] = {}
_worldwide_cache_locks = {chart: Lock() for chart in CHARTS}


def _fetch_chart_items(region: str, chart: str, limit: int = 100) -> list[dict[str, object]]:
    feed_url = f"https://itunes.apple.com/{region}/rss/{CHARTS[chart]}/limit={limit}/explicit=true/json"
    response = requests.get(
        feed_url,
        headers={"User-Agent": "iTunesChartsExplorer/1.0"},
        timeout=12,
    )
    response.raise_for_status()
    payload = response.json()

    entries = payload.get("feed", {}).get("entry", [])
    if isinstance(entries, dict):
        entries = [entries]
    if not isinstance(entries, list):
        entries = []

    items: list[dict[str, object]] = []
    for rank, entry in enumerate(entries, start=1):
        if not isinstance(entry, dict):
            continue
        title = entry.get("im:name", {}).get("label", "Untitled")
        artist = entry.get("im:artist", {}).get("label", "Unknown artist")
        images = entry.get("im:image", [])
        image = images[-1].get("label") if images and isinstance(images[-1], dict) else None
        links = entry.get("link", [])
        if isinstance(links, dict):
            links = [links]
        link = next(
            (
                item.get("attributes", {}).get("href", "")
                for item in links
                if isinstance(item, dict)
                and urlparse(item.get("attributes", {}).get("href", "")).scheme == "https"
            ),
            "",
        )
        identity = entry.get("id", {})
        identity_attributes = identity.get("attributes", {}) if isinstance(identity, dict) else {}
        item_id = identity_attributes.get("im:id", "")
        if not item_id and isinstance(identity, dict):
            identity_label = identity.get("label", "")
            if isinstance(identity_label, str):
                id_match = re.search(r"(?:/id|[?&]i=)(\d+)", identity_label)
                item_id = id_match.group(1) if id_match else ""
        items.append(
            {
                "itemId": str(item_id),
                "rank": rank,
                "title": str(title),
                "artist": str(artist),
                "image": image if isinstance(image, str) and image.startswith("https://") else None,
                "link": link,
            }
        )
    return items


@app.get("/api/chart")
def get_chart(
    region: str = Query(default="us", pattern="^[a-z]{2}$"),
    chart: Literal["songs", "albums", "videos"] = "songs",
    limit: int = Query(default=100, ge=10, le=100),
) -> dict[str, object]:
    if region not in REGIONS.values():
        raise HTTPException(status_code=422, detail="Choose a supported country or region.")
    try:
        items = _fetch_chart_items(region, chart, limit)
    except requests.RequestException as error:
        raise HTTPException(status_code=502, detail="Could not reach Apple’s chart feed. Please try again.") from error
    except ValueError as error:
        raise HTTPException(status_code=502, detail="Apple’s chart feed returned an unexpected response.") from error
    return {"region": region, "chart": chart, "items": items}


@app.get("/api/worldwide-chart")
def get_worldwide_chart(
    chart: Literal["songs", "albums", "videos"] = "songs",
    terms: str = Query(default="", max_length=500),
) -> dict[str, object]:
    now = time.monotonic()
    with _worldwide_cache_locks[chart]:
        cached = _worldwide_cache.get(chart)
        if cached and now - cached[0] < WORLDWIDE_CACHE_SECONDS:
            _, all_items, regions_available, failed_regions, updated_at = cached
        else:
            all_items: list[dict[str, object]] = []
            failed_regions = 0
            regions_available = 0
            with ThreadPoolExecutor(max_workers=16) as executor:
                future_regions = {
                    executor.submit(_fetch_chart_items, region_code, chart, 100): (region_name, region_code)
                    for region_name, region_code in REGIONS.items()
                }
                for future in as_completed(future_regions):
                    region_name, region_code = future_regions[future]
                    try:
                        region_items = future.result()
                    except (requests.RequestException, ValueError, KeyError, TypeError):
                        failed_regions += 1
                        continue
                    regions_available += 1
                    for item in region_items:
                        item["region"] = region_name
                        item["regionCode"] = region_code
                    all_items.extend(region_items)
            if not regions_available:
                raise HTTPException(status_code=502, detail="Could not reach any Apple chart storefronts. Please try again.")
            updated_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
            _worldwide_cache[chart] = (time.monotonic(), all_items, regions_available, failed_regions, updated_at)

    search_terms = [term.strip().casefold() for term in re.split(r"[\n,]+", terms) if term.strip()][:10]

    def item_matches(item: dict[str, object]) -> bool:
        title = str(item["title"]).strip().casefold()
        artist = str(item["artist"]).strip().casefold()
        return any(
            artist == term
            or title == term
            or title.startswith(f"{term} (")
            or title.startswith(f"{term} -")
            for term in search_terms
        )

    matching_items = [item for item in all_items if not search_terms or item_matches(item)]
    return {
        "chart": chart,
        "items": matching_items,
        "regionsAvailable": regions_available,
        "regionsTotal": len(REGIONS),
        "failedRegions": failed_regions,
        "updatedAt": updated_at,
    }
