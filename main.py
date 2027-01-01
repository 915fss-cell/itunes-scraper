import asyncio
import logging
import re
import time
from contextlib import asynccontextmanager
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, datetime, timezone
from threading import Lock
from typing import Literal
from urllib.parse import urlparse

import requests
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse
from starlette.concurrency import run_in_threadpool

from countrydata import REGIONS
from history_dashboard import HISTORY_PAGE_HTML
from history_store import (
    HistoryStorageError,
    close_history_pool,
    list_history_calendar,
    list_history_snapshot_times,
    list_history_snapshots,
    list_latest_chart_snapshots,
    list_previous_chart_ranks,
    save_chart_snapshots,
)
from worldwide_dashboard import WORLDWIDE_DASHBOARD_HTML

CHARTS = {
    "songs": "topsongs",
    "albums": "topalbums",
    "videos": "topmusicvideos",
}

logger = logging.getLogger(__name__)
REGION_NAMES_BY_CODE = {code: name for name, code in REGIONS.items()}


@asynccontextmanager
async def lifespan(_: FastAPI):
    try:
        yield
    finally:
        await close_history_pool()


app = FastAPI(title="iTunes Charts Worldwide", lifespan=lifespan)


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
  <meta name="theme-color" content="#f5f7fb">
  <meta name="description" content="Explore live iTunes Store charts from countries and regions around the world.">
  <title>iTunes Charts Worldwide</title>
  <style>
    :root {
      color-scheme: light;
      --canvas: #f5f7fb;
      --surface: #fff;
      --ink: #1d2942;
      --muted: #718099;
      --line: #e1e6ef;
      --accent: #5965f2;
      --itunes-gradient: linear-gradient(110deg, #ff5d68 0%, #bd50d5 52%, #36b9ef 100%);
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: var(--canvas);
      color: var(--ink);
    }
    * { box-sizing: border-box; }
    body { margin: 0; min-height: 100vh; background: var(--canvas); color: var(--ink); }
    button, select { font: inherit; }
    .layout { display: grid; grid-template-columns: 280px minmax(0, 1fr); width: min(100% - 2rem, 1360px); min-height: calc(100vh - 4.5rem); margin-inline: auto; }
    aside { padding: 2rem 1.5rem; background: var(--surface); border-right: 1px solid var(--line); }
    .eyebrow { color: var(--accent); font-size: .76rem; font-weight: 750; letter-spacing: .14em; text-transform: uppercase; }
    label { display: block; margin: 1.5rem 0 .5rem; color: var(--muted); font-size: .9rem; }
    select { width: 100%; padding: .8rem; border: 1px solid var(--line); border-radius: .7rem; background: var(--surface); color: var(--ink); }
    .hint { margin-top: 1.5rem; color: var(--muted); font-size: .9rem; line-height: 1.55; }
    main { min-width: 0; padding: 2.7rem clamp(1.5rem, 5vw, 5rem); }
    h1 { margin: .5rem 0 1rem; font-size: clamp(2.5rem, 6vw, 4.5rem); font-weight: 780; letter-spacing: -.065em; line-height: 1.02; }
    .intro { max-width: 650px; color: var(--muted); font-size: 1.08rem; line-height: 1.55; }
    .tabs { display: flex; gap: 1.2rem; margin-top: 1.6rem; border-bottom: 1px solid var(--line); }
    .tab { padding: .7rem 0; border: 0; border-bottom: 2px solid transparent; background: none; color: var(--ink); cursor: pointer; }
    .tab[aria-selected="true"] { color: var(--accent); background-image: var(--itunes-gradient); background-position: bottom left; background-size: 100% 2px; background-repeat: no-repeat; }
    .tab:focus-visible, select:focus-visible, a:focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; }
    .status { min-height: 2.5rem; padding-top: 1rem; color: var(--muted); font-size: .9rem; }
    .scan-button { margin-top: 1.25rem; padding: .8rem 1.1rem; border: 0; border-radius: .7rem; background: var(--accent); color: #fff; font: inherit; font-weight: 700; cursor: pointer; }
    .scan-button:hover:not(:disabled) { filter: brightness(.94); }
    .scan-button:disabled { opacity: .62; cursor: wait; }
    .chart-list { display: grid; gap: .75rem; }
    .chart-item { display: grid; grid-template-columns: 76px minmax(0, 1fr); gap: 1rem; align-items: center; padding: 1rem; border: 1px solid var(--line); border-radius: 1rem; background: var(--surface); box-shadow: 0 2px 8px rgba(29, 41, 66, .04); }
    .artwork { width: 76px; height: 76px; border-radius: .7rem; object-fit: cover; background: var(--canvas); }
    .rank { margin-right: .5rem; color: var(--accent); font-variant-numeric: tabular-nums; font-weight: 750; }
    .title { color: var(--ink); font-weight: 650; line-height: 1.4; }
    .artist { margin-top: .3rem; color: var(--muted); font-size: .9rem; line-height: 1.5; }
    .store-link { display: inline-block; margin-top: .55rem; color: var(--accent); font-size: .9rem; text-decoration: none; }
    .store-link:hover { color: var(--ink); text-decoration: underline; }
    .error { color: var(--ink); }
    .site-header { border-bottom: 1px solid var(--line); background: var(--surface); }
    .site-header-inner { display: flex; align-items: center; justify-content: space-between; gap: 1rem; width: min(100% - 2rem, 1360px); min-height: 4.5rem; margin-inline: auto; }
    .site-brand { display: inline-flex; align-items: center; gap: .65rem; color: var(--ink); font-size: 1.05rem; font-weight: 750; letter-spacing: -.02em; text-decoration: none; white-space: nowrap; }
    .site-brand img { width: 2.25rem; height: 2.25rem; border-radius: 50%; object-fit: cover; }
    .site-nav { display: flex; align-items: center; gap: 1.25rem; }
    .site-nav a { color: var(--muted); font-size: .92rem; text-decoration: none; }
    .site-nav a[aria-current="page"] { color: var(--accent); }
    .site-nav a:hover { color: var(--ink); }
    @media (max-width: 700px) {
      .layout { grid-template-columns: 1fr; width: 100%; }
      aside { padding: 1.25rem 1.25rem 1.5rem; border-right: 0; border-bottom: 1px solid var(--line); }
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
      <a class="site-brand" href="/"><img src="https://hebbkx1anhila5yf.public.blob.vercel-storage.com/2b2a4e79ffe23cdf4f460f9dcbd3028c-nNwAAg3qNQP7UbugAUc1HlQSugtClS.jpg" alt="" aria-hidden="true">iTunes Charts</a>
      <nav class="site-nav" aria-label="Main navigation">
        <a href="/" aria-current="page">Charts</a>
        <a href="/live-filter">Live filter</a>
        <a href="/history">History</a>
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
      <button class="scan-button" id="scan-chart" type="button">Scan charts</button>
      <p class="status" id="status" role="status" aria-live="polite">Choose a storefront and chart, then click Scan charts.</p>
      <section class="chart-list" id="chart-list" aria-label="Chart entries"></section>
    </main>
  </div>
  <script>
    const regionSelect = document.querySelector("#region");
    const regionName = document.querySelector("#region-name");
    const chartList = document.querySelector("#chart-list");
    const status = document.querySelector("#status");
    const scanButton = document.querySelector("#scan-chart");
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
      status.textContent = "Scanning charts…";
      chartList.replaceChildren();
      scanButton.disabled = true;
      scanButton.textContent = "Scanning…";
      regionSelect.disabled = true;
      document.querySelectorAll("[data-chart]").forEach((button) => button.disabled = true);
      const query = new URLSearchParams({ region, chart: activeChart, limit: "100" });
      try {
        const response = await fetch(`/api/chart?${query}`);
        const payload = await response.json();
        if (!response.ok) throw new Error(payload.detail || "Could not load the chart.");
        renderItems(payload.items);
        const chartStatus = `${payload.items.length} entries · ${regionName.textContent} storefront`;
        status.textContent = payload.historySaved ? chartStatus : `${chartStatus} The history snapshot could not be saved.`;
      } catch (error) {
        status.className = "status error";
        status.textContent = error.message || "Could not reach Apple’s chart feed. Please try again.";
      } finally {
        scanButton.disabled = false;
        scanButton.textContent = "Scan charts";
        regionSelect.disabled = false;
        document.querySelectorAll("[data-chart]").forEach((button) => button.disabled = false);
      }
    }

    function resetChartResults() {
      chartList.replaceChildren();
      status.className = "status";
      status.textContent = "Selection changed. Click Scan charts to fetch the latest chart.";
    }

    scanButton.addEventListener("click", loadChart);
    document.querySelectorAll("[data-chart]").forEach((button) => {
      button.addEventListener("click", () => {
        activeChart = button.dataset.chart;
        document.querySelectorAll("[data-chart]").forEach((tab) => tab.setAttribute("aria-selected", String(tab === button)));
        resetChartResults();
      });
    });
    regionSelect.addEventListener("change", resetChartResults);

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


@app.get("/history", response_class=HTMLResponse)
def history() -> str:
    return HISTORY_PAGE_HTML


@app.get("/api/regions")
def get_regions() -> dict[str, dict[str, str]]:
    return {"regions": REGIONS}


@app.get("/api/history/calendar")
async def get_history_calendar(
    year: int | None = Query(default=None, ge=2000, le=9998),
    month: int | None = Query(default=None, ge=1, le=12),
) -> dict[str, object]:
    if (year is None) != (month is None):
        raise HTTPException(status_code=422, detail="Choose both a year and month.")
    try:
        return await list_history_calendar(year, month)
    except HistoryStorageError as error:
        logger.exception("Unable to load chart history calendar")
        raise HTTPException(status_code=503, detail="History storage is temporarily unavailable.") from error


@app.get("/api/history/times")
async def get_history_snapshot_times(
    chart: Literal["songs", "albums", "videos"],
    snapshot_date: date = Query(alias="date"),
    hour: int = Query(ge=0, le=23),
) -> dict[str, list[str]]:
    try:
        times = await list_history_snapshot_times(snapshot_date, chart, hour)
    except HistoryStorageError as error:
        logger.exception("Unable to load chart snapshot times")
        raise HTTPException(status_code=503, detail="History storage is temporarily unavailable.") from error
    return {"times": [snapshot_time.isoformat() for snapshot_time in times]}


@app.get("/api/history")
async def get_history(
    region: str | None = Query(default=None, pattern="^[a-z]{2}$"),
    chart: Literal["songs", "albums", "videos"] | None = None,
    snapshot_date: date | None = Query(default=None, alias="date"),
    hour: int | None = Query(default=None, ge=0, le=23),
    minute: int | None = Query(default=None, ge=0, le=59),
    limit: int = Query(default=20, ge=1, le=50),
    offset: int = Query(default=0, ge=0, le=1_000_000),
) -> dict[str, object]:
    if region is not None and region not in REGION_NAMES_BY_CODE:
        raise HTTPException(status_code=422, detail="Choose a supported country or region.")
    try:
        snapshots, total = await list_history_snapshots(region, chart, snapshot_date, hour, minute, limit, offset)
    except HistoryStorageError as error:
        logger.exception("Unable to load chart history")
        raise HTTPException(status_code=503, detail="History storage is temporarily unavailable.") from error
    return {"snapshots": snapshots, "total": total, "limit": limit, "offset": offset}


WORLDWIDE_CACHE_SECONDS = 300
SELECTED_ARTISTS = {"felix", "olivia rodrigo", "illit"}
SELECTED_SONGS = {"unfair"}
_worldwide_cache: dict[str, tuple[float, list[dict[str, object]], int, int, str, bool]] = {}
_worldwide_cache_locks = {chart: Lock() for chart in CHARTS}
_worldwide_fetch_locks = {chart: asyncio.Lock() for chart in CHARTS}
_manual_scan_lock = asyncio.Lock()
_last_manual_scan_at = 0.0
MANUAL_SCAN_COOLDOWN_SECONDS = 600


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
async def get_chart(
    region: str = Query(default="us", pattern="^[a-z]{2}$"),
    chart: Literal["songs", "albums", "videos"] = "songs",
    limit: int = Query(default=100, ge=10, le=100),
) -> dict[str, object]:
    if region not in REGION_NAMES_BY_CODE:
        raise HTTPException(status_code=422, detail="Choose a supported country or region.")
    try:
        items = await run_in_threadpool(_fetch_chart_items, region, chart, limit)
    except requests.RequestException as error:
        raise HTTPException(status_code=502, detail="Could not reach Apple’s chart feed. Please try again.") from error
    except ValueError as error:
        raise HTTPException(status_code=502, detail="Apple’s chart feed returned an unexpected response.") from error

    history_saved = True
    try:
        await save_chart_snapshots(chart, [(region, REGION_NAMES_BY_CODE[region], items)])
    except HistoryStorageError:
        logger.exception("Unable to save chart snapshot")
        history_saved = False
    return {"region": region, "chart": chart, "items": items, "historySaved": history_saved}


def _fetch_worldwide_chart(
    chart: str,
) -> tuple[list[dict[str, object]], int, int, str, list[tuple[str, str, list[dict[str, object]]]]]:
    all_items: list[dict[str, object]] = []
    snapshots: list[tuple[str, str, list[dict[str, object]]]] = []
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
            snapshots.append((region_code, region_name, region_items))
    return all_items, regions_available, failed_regions, datetime.now(timezone.utc).isoformat(timespec="seconds"), snapshots


async def scan_all_chart_types() -> dict[str, object]:
    saved_regions: set[str] = set()
    snapshots_saved = 0
    items_saved = 0
    failed_feeds = 0
    updated_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    for chart in CHARTS:
        async with _worldwide_fetch_locks[chart]:
            all_items, regions_available, failed_regions, updated_at, snapshots = await run_in_threadpool(
                _fetch_worldwide_chart, chart
            )
            if not regions_available:
                raise RuntimeError(f"Could not reach any storefronts for the {chart} chart.")
            await save_chart_snapshots(chart, snapshots)
            saved_regions.update(region_code for region_code, _, _ in snapshots)
            snapshots_saved += len(snapshots)
            items_saved += sum(len(items) for _, _, items in snapshots)
            failed_feeds += failed_regions
            with _worldwide_cache_locks[chart]:
                _worldwide_cache[chart] = (
                    time.monotonic(),
                    all_items,
                    regions_available,
                    failed_regions,
                    updated_at,
                    True,
                )

    return {
        "chartTypes": len(CHARTS),
        "regionsSaved": len(saved_regions),
        "snapshotsSaved": snapshots_saved,
        "itemsSaved": items_saved,
        "failedFeeds": failed_feeds,
        "updatedAt": updated_at,
    }


@app.post("/api/scan")
async def trigger_full_scan() -> dict[str, object]:
    global _last_manual_scan_at
    async with _manual_scan_lock:
        now = time.monotonic()
        elapsed = now - _last_manual_scan_at
        cache_available = True
        for chart in CHARTS:
            with _worldwide_cache_locks[chart]:
                if chart not in _worldwide_cache:
                    cache_available = False
                    break
        if cache_available and elapsed < MANUAL_SCAN_COOLDOWN_SECONDS:
            retry_after = max(1, int(MANUAL_SCAN_COOLDOWN_SECONDS - elapsed))
            raise HTTPException(
                status_code=429,
                detail=f"A full scan ran recently. Try again in about {retry_after} seconds.",
                headers={"Retry-After": str(retry_after)},
            )
        try:
            result = await scan_all_chart_types()
        except HistoryStorageError as error:
            logger.exception("Unable to save full chart scan")
            raise HTTPException(status_code=503, detail="History storage is temporarily unavailable.") from error
        except (requests.RequestException, RuntimeError, ValueError) as error:
            logger.exception("Unable to complete full chart scan")
            raise HTTPException(status_code=502, detail="Could not complete the full chart scan.") from error
        _last_manual_scan_at = time.monotonic()
        return result


@app.get("/api/worldwide-chart/cached")
async def get_cached_worldwide_chart(
    chart: Literal["songs", "albums", "videos"] = "songs",
    terms: str = Query(default="", max_length=500),
) -> dict[str, object]:
    with _worldwide_cache_locks[chart]:
        cached = _worldwide_cache.get(chart)

    if cached is None:
        try:
            snapshots = await list_latest_chart_snapshots(chart)
        except HistoryStorageError as error:
            logger.exception("Unable to load latest saved chart results")
            raise HTTPException(status_code=503, detail="History storage is temporarily unavailable.") from error
        if not snapshots:
            raise HTTPException(status_code=409, detail="No chart scan or saved history is available yet.")

        all_items = [
            {
                **item,
                "regionCode": snapshot["regionCode"],
                "region": snapshot["region"],
                "hasPreviousSnapshot": snapshot["hasPreviousSnapshot"],
            }
            for snapshot in snapshots
            for item in snapshot["items"]
        ]
        regions_available = len(snapshots)
        failed_regions = max(0, len(REGIONS) - regions_available)
        updated_at = str(snapshots[0]["fetchedAt"])
        history_saved = True
    else:
        _, all_items, regions_available, failed_regions, updated_at, history_saved = cached

    search_terms = [term.strip().casefold() for term in terms.replace(",", "\n").splitlines() if term.strip()][:10]

    def selected_item_matches(item: dict[str, object]) -> bool:
        title = str(item["title"]).strip().casefold()
        artist = str(item["artist"]).strip().casefold()
        return artist in SELECTED_ARTISTS or (title in SELECTED_SONGS and artist == "felix")

    def item_matches_search(item: dict[str, object]) -> bool:
        title = str(item["title"]).strip().casefold()
        artist = str(item["artist"]).strip().casefold()
        return any(
            artist == term
            or title == term
            or title.startswith(f"{term} (")
            or title.startswith(f"{term} -")
            for term in search_terms
        )

    matching_items = [
        item for item in all_items
        if selected_item_matches(item) and (not search_terms or item_matches_search(item))
    ]
    try:
        previous_ranks, regions_with_previous = await list_previous_chart_ranks(chart)
    except HistoryStorageError as error:
        logger.exception("Unable to read previous chart ranks")
        raise HTTPException(status_code=503, detail="History storage is temporarily unavailable.") from error

    for item in matching_items:
        region_code = str(item.get("regionCode") or "")
        item["previousRank"] = previous_ranks.get(region_code, {}).get(str(item.get("itemId") or ""))
        item["hasPreviousSnapshot"] = region_code in regions_with_previous

    return {
        "chart": chart,
        "items": matching_items,
        "regionsAvailable": regions_available,
        "regionsTotal": len(REGIONS),
        "failedRegions": failed_regions,
        "updatedAt": updated_at,
        "historySaved": history_saved,
    }


@app.get("/api/worldwide-chart")
async def get_worldwide_chart(
    chart: Literal["songs", "albums", "videos"] = "songs",
    terms: str = Query(default="", max_length=500),
) -> dict[str, object]:
    async with _worldwide_fetch_locks[chart]:
        now = time.monotonic()
        with _worldwide_cache_locks[chart]:
            cached = _worldwide_cache.get(chart)

        if cached and now - cached[0] < WORLDWIDE_CACHE_SECONDS:
            _, all_items, regions_available, failed_regions, updated_at, history_saved = cached
        else:
            all_items, regions_available, failed_regions, updated_at, snapshots = await run_in_threadpool(
                _fetch_worldwide_chart, chart
            )
            if not regions_available:
                raise HTTPException(status_code=502, detail="Could not reach any Apple chart storefronts. Please try again.")
            history_saved = True
            try:
                await save_chart_snapshots(chart, snapshots)
            except HistoryStorageError:
                logger.exception("Unable to save worldwide chart snapshots")
                history_saved = False
            with _worldwide_cache_locks[chart]:
                _worldwide_cache[chart] = (
                    time.monotonic(),
                    all_items,
                    regions_available,
                    failed_regions,
                    updated_at,
                    history_saved,
                )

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
        "historySaved": history_saved,
    }
