WORLDWIDE_DASHBOARD_HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#f5f7fb">
  <meta name="description" content="Follow songs, albums, and music videos charting across Apple storefronts worldwide.">
  <title>iTunes Charts Worldwide</title>
  <style>
    :root {
      color-scheme: light;
      --canvas: #f5f7fb;
      --surface: rgb(255 255 255);
      --ink: #1d2942;
      --muted: #718099;
      --line: #e1e6ef;
      --accent: #5965f2;
      --itunes-gradient: linear-gradient(110deg, #ff5d68 0%, #bd50d5 52%, #36b9ef 100%);
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: var(--canvas);
      color: var(--ink);
      font-synthesis: none;
      text-rendering: optimizeLegibility;
    }
    * { box-sizing: border-box; }
    body { margin: 0; min-height: 100vh; background: var(--canvas); color: var(--ink); }
    button, input { font: inherit; }
    button:focus-visible, input:focus-visible, a:focus-visible { outline: 3px solid var(--accent); outline-offset: 3px; }
    .sr-only { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip: rect(0, 0, 0, 0); white-space: nowrap; border: 0; }
    .shell { width: min(100% - 2rem, 1360px); margin-inline: auto; padding: 2rem 0 4rem; }
    .topbar { display: flex; align-items: flex-end; justify-content: space-between; gap: 1.5rem; }
    h1 { margin: 0; font-size: clamp(2rem, 4vw, 2.75rem); font-weight: 760; letter-spacing: -.055em; line-height: 1.1; }
    .subhead { display: flex; flex-wrap: wrap; align-items: center; gap: .6rem; margin: .65rem 0 0; color: var(--muted); font-size: .94rem; }
    .live-dot { width: .55rem; height: .55rem; border-radius: 50%; background: var(--accent); }
    .tabs { display: flex; align-items: center; gap: .3rem; margin-top: 2rem; border-bottom: 1px solid var(--line); }
    .chart-tab { min-height: 2.9rem; padding: .7rem .95rem; border: 0; border-bottom: 3px solid transparent; background: transparent; color: var(--muted); font-size: .98rem; font-weight: 650; cursor: pointer; }
    .chart-tab[aria-selected="true"] { border-bottom-color: transparent; background-image: var(--itunes-gradient); background-position: bottom left; background-size: 100% 3px; background-repeat: no-repeat; color: var(--accent); }
    .controls { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 1rem; padding: 1.25rem 0; }
    .all-regions .controls { display: none; }
    .scan-controls { display: flex; align-items: center; gap: .75rem; width: 100%; }
    .scan-button { min-height: 2.7rem; padding: .6rem 1rem; border: 0; border-radius: .55rem; background: var(--accent); color: white; font-weight: 700; cursor: pointer; }
    .scan-button:disabled { cursor: wait; opacity: .7; }
    .scan-hint { color: var(--muted); font-size: .84rem; line-height: 1.4; }
    .search-wrap { display: grid; gap: .35rem; width: min(100%, 520px); }
    .search-label { color: var(--muted); font-size: .83rem; font-weight: 650; }
    .search { width: 100%; min-height: 2.7rem; padding: .65rem .85rem; border: 1px solid rgba(117, 131, 154, .4); border-radius: .55rem; background: var(--surface); color: var(--ink); }
    .view-switch { display: inline-flex; padding: .25rem; border: 1px solid rgba(117, 131, 154, .22); border-radius: .8rem; background: rgba(117, 131, 154, .12); }
    .view-button { display: inline-flex; align-items: center; gap: .4rem; min-height: 2.35rem; padding: .5rem .85rem; border: 0; border-radius: .58rem; background: transparent; color: var(--muted); font-size: .9rem; font-weight: 650; cursor: pointer; }
    .view-button[aria-pressed="true"] { background: var(--surface); color: var(--ink); box-shadow: 0 1px 3px rgba(22, 38, 62, .12); }
    .status { min-height: 2.6rem; margin: 0; padding: .65rem 0; color: var(--muted); font-size: .9rem; line-height: 1.5; }
    .status.error { color: var(--ink); }
    .results { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); align-items: start; gap: 1.5rem; }
    .chart-card { overflow: hidden; border: 1px solid rgba(117, 131, 154, .25); border-radius: 1rem; background: var(--surface); box-shadow: 0 2px 8px rgba(22, 38, 62, .04); }
    .card-heading { display: flex; align-items: center; gap: .8rem; min-height: 4.8rem; padding: .85rem 1rem; border-bottom: 1px solid rgba(117, 131, 154, .25); }
    .artwork { flex: 0 0 2.9rem; width: 2.9rem; height: 2.9rem; border-radius: .7rem; object-fit: cover; background: var(--canvas); }
    .heading-copy { min-width: 0; flex: 1; }
    .card-title { overflow: hidden; margin: 0; color: var(--ink); font-size: .98rem; font-weight: 700; line-height: 1.35; text-overflow: ellipsis; white-space: nowrap; }
    .card-subtitle { overflow: hidden; margin: .15rem 0 0; color: var(--muted); font-size: .82rem; line-height: 1.4; text-overflow: ellipsis; white-space: nowrap; }
    .count-pill { flex: 0 0 auto; padding: .35rem .55rem; border-radius: .5rem; background: color-mix(in srgb, var(--accent) 8%, transparent); color: var(--accent); font-size: .78rem; font-weight: 700; white-space: nowrap; }
    .card-table { width: 100%; border-collapse: collapse; text-align: left; }
    .card-table th { padding: .6rem .95rem; color: var(--muted); font-size: .7rem; font-weight: 700; letter-spacing: .1em; text-transform: uppercase; }
    .card-table td { padding: .68rem .95rem; border-top: 1px solid rgba(117, 131, 154, .2); color: var(--ink); font-size: .86rem; line-height: 1.35; }
    .card-table td:first-child { width: 4.6rem; font-weight: 700; font-variant-numeric: tabular-nums; }
    .card-table td:last-child { width: 3rem; text-align: right; }
    .movement { color: var(--accent); font-size: .78rem; font-weight: 700; white-space: nowrap; }
    .movement.neutral { color: var(--muted); font-weight: 550; }
    .region-cell { color: var(--ink); }
    .track-cell { min-width: 0; }
    .track-name { display: block; overflow: hidden; color: var(--ink); font-weight: 650; text-decoration: none; text-overflow: ellipsis; white-space: nowrap; }
    .track-artist { display: block; overflow: hidden; margin-top: .15rem; color: var(--muted); font-size: .78rem; text-overflow: ellipsis; white-space: nowrap; }
    .outbound { color: var(--accent); font-size: .85rem; text-decoration: none; white-space: nowrap; }
    .empty { grid-column: 1 / -1; padding: 3rem 1.5rem; border: 1px dashed rgba(117, 131, 154, .4); border-radius: 1rem; color: var(--muted); text-align: center; line-height: 1.55; }
    .empty strong { display: block; margin-bottom: .35rem; color: var(--ink); }
    .site-header { border-bottom: 1px solid var(--line); background: var(--surface); }
    .site-header-inner { display: flex; align-items: center; justify-content: space-between; gap: 1rem; width: min(100% - 2rem, 1360px); min-height: 4.5rem; margin-inline: auto; }
    .site-brand { display: inline-flex; align-items: center; gap: .65rem; color: var(--ink); font-size: 1.05rem; font-weight: 750; letter-spacing: -.02em; text-decoration: none; white-space: nowrap; }
    .site-brand img { width: 2.25rem; height: 2.25rem; border-radius: 50%; object-fit: cover; }
    .site-nav { display: flex; align-items: center; gap: 1.25rem; }
    .site-nav a { color: var(--muted); font-size: .9rem; text-decoration: none; }
    .site-nav a[aria-current="page"] { color: var(--accent); }
    .site-nav a:hover { color: var(--ink); }
    @media (max-width: 1000px) { .results { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1rem; } }
    @media (max-width: 650px) {
      .shell { width: min(100% - 1.25rem, 1360px); padding-top: 1.35rem; }
      .topbar { align-items: flex-start; }
      .tabs { overflow-x: auto; margin-top: 1.5rem; }
      .chart-tab { flex: 0 0 auto; padding-inline: .7rem; font-size: .9rem; }
      .controls { align-items: stretch; }
      .view-switch { align-self: flex-start; }
      .results { grid-template-columns: 1fr; }
      .card-table td, .card-table th { padding-inline: .8rem; }
    }
    @media (prefers-reduced-motion: reduce) { *, *::before, *::after { scroll-behavior: auto !important; } }
  </style>
</head>
<body>
  <header class="site-header">
    <div class="site-header-inner">
      <a class="site-brand" href="/"><img src="https://hebbkx1anhila5yf.public.blob.vercel-storage.com/2b2a4e79ffe23cdf4f460f9dcbd3028c-nNwAAg3qNQP7UbugAUc1HlQSugtClS.jpg" alt="" aria-hidden="true">iTunes Charts</a>
      <nav class="site-nav" aria-label="Main navigation">
        <a href="/">Charts</a>
        <a href="/live-filter">Live filter</a>
        <a href="/history">History</a>
      </nav>
    </div>
  </header>
  <main class="shell">
    <header class="topbar">
      <div>
        <h1>iTunes Charts</h1>
        <p class="subhead"><span class="live-dot" aria-hidden="true"></span><span id="chart-count">Worldwide chart tracker</span><span id="updated-at"></span></p>
      </div>
    </header>
    <nav class="tabs" role="tablist" aria-label="Release chart type">
      <button class="chart-tab" type="button" role="tab" aria-selected="true" data-chart="songs">Top songs</button>
      <button class="chart-tab" type="button" role="tab" aria-selected="false" data-chart="albums">Top albums</button>
      <button class="chart-tab" type="button" role="tab" aria-selected="false" data-chart="videos">Top music videos</button>
    </nav>
    <section class="controls" aria-label="Chart display controls">
      <div class="scan-controls" id="scan-controls">
        <button class="scan-button" id="scan-all" type="button">Scan all charts</button>
        <span class="scan-hint">Capture all charts for History. Movement shows rank change since the previous saved update.</span>
      </div>
      <label class="search-wrap" for="targets">
        <span class="search-label">Artists and releases</span>
        <input class="search" id="targets" name="targets" value="Felix, Unfair, Olivia Rodrigo, ILLIT" autocomplete="off" spellcheck="false" aria-describedby="target-hint">
        <span class="search-label" id="target-hint">Separate names with commas. Results refresh as you type.</span>
      </label>
      <div class="view-switch" role="group" aria-label="Group chart results by">
        <button class="view-button" type="button" aria-pressed="true" data-view="release">Release</button>
        <button class="view-button" type="button" aria-pressed="false" data-view="region">Region</button>
      </div>
    </section>
    <p class="status" id="status" role="status" aria-live="polite">Loading Apple charts…</p>
    <section class="results" id="results" aria-label="Chart results"></section>
  </main>
  <script>
    const results = document.querySelector("#results");
    const status = document.querySelector("#status");
    const targetInput = document.querySelector("#targets");
    const countLabel = document.querySelector("#chart-count");
    const updatedLabel = document.querySelector("#updated-at");
    const scanButton = document.querySelector("#scan-all");
    const isLiveFilter = window.location.pathname === "/live-filter";
    let hasScanned = false;
    if (!isLiveFilter) {
      document.body.classList.add("all-regions");
      document.title = "All Regions · iTunes Charts";
      document.querySelector("h1").textContent = "All iTunes Charts";
      document.querySelector(".site-nav a[href='/']").setAttribute("aria-current", "page");
      document.querySelector(".site-nav a[href='/']").textContent = "Charts";
    } else {
      document.title = "Live Filter · iTunes Charts";
      document.querySelector("h1").textContent = "Live Filter";
      document.querySelector(".site-nav a[href='/live-filter']").setAttribute("aria-current", "page");
      document.querySelector(".site-nav a[href='/']").removeAttribute("aria-current");
    }
    let activeChart = "songs";
    let activeView = "release";
    let latestPayload = null;
    let requestController = null;
    let searchTimer = null;

    function appendText(parent, tag, className, text) {
      const node = document.createElement(tag);
      if (className) node.className = className;
      node.textContent = text;
      parent.append(node);
      return node;
    }

    function makeImage(item) {
      const image = document.createElement("img");
      image.className = "artwork";
      image.alt = "";
      image.loading = "lazy";
      if (item.image) image.src = item.image;
      return image;
    }

    function makeLink(parent, item, label) {
      if (!item.link) return;
      const link = document.createElement("a");
      link.className = "outbound";
      link.href = item.link;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      link.textContent = label;
      link.setAttribute("aria-label", `Open ${item.title} by ${item.artist} in Apple Music`);
      parent.append(link);
    }

    function addMovement(cell, item) {
      const movement = document.createElement("span");
      movement.className = "movement";
      if (!item.hasPreviousSnapshot) {
        movement.classList.add("neutral");
        movement.textContent = "—";
        movement.title = "No earlier saved update";
      } else if (item.previousRank === null || item.previousRank === undefined) {
        movement.textContent = "NEW";
        movement.title = "New to the chart since the previous saved update";
      } else {
        const change = item.previousRank - item.rank;
        movement.classList.toggle("neutral", change === 0);
        movement.textContent = change > 0 ? `↑ ${change}` : change < 0 ? `↓ ${Math.abs(change)}` : "—";
        movement.title = change === 0
          ? `Unchanged at #${item.rank}`
          : `${change > 0 ? "Up" : "Down"} ${Math.abs(change)} places, from #${item.previousRank} to #${item.rank}`;
      }
      movement.setAttribute("aria-label", movement.title);
      cell.append(movement);
    }

    function groupReleases(items) {
      const releases = new Map();
      for (const item of items) {
        const key = item.itemId || `${item.title.toLocaleLowerCase()}|${item.artist.toLocaleLowerCase()}`;
        if (!releases.has(key)) {
          releases.set(key, { ...item, regions: [] });
        }
        const release = releases.get(key);
        if (!release.regions.some((region) => region.regionCode === item.regionCode)) {
          release.regions.push(item);
        }
        if (!release.image && item.image) release.image = item.image;
        if (!release.link && item.link) release.link = item.link;
      }
      return [...releases.values()].sort((a, b) => a.title.localeCompare(b.title));
    }

    function renderReleaseView(items) {
      const releases = groupReleases(items);
      if (!releases.length) return showEmpty();
      let displayedReleases = 0;
      const batchSize = 60;
      const renderNextBatch = () => {
        for (const release of releases.slice(displayedReleases, displayedReleases + batchSize)) {
        const card = document.createElement("article");
        card.className = "chart-card";
        const heading = document.createElement("header");
        heading.className = "card-heading";
        heading.append(makeImage(release));
        const copy = document.createElement("div");
        copy.className = "heading-copy";
        appendText(copy, "h2", "card-title", release.title);
        appendText(copy, "p", "card-subtitle", release.artist);
        heading.append(copy);
        appendText(heading, "span", "count-pill", `${release.regions.length} ${release.regions.length === 1 ? "region" : "regions"}`);
        card.append(heading);
        const table = document.createElement("table");
        table.className = "card-table";
        table.innerHTML = "<thead><tr><th scope=\"col\">Rank</th><th scope=\"col\">Movement</th><th scope=\"col\">Country</th><th scope=\"col\"><span class=\"sr-only\">Apple Music link</span></th></tr></thead>";
        const body = document.createElement("tbody");
        release.regions.sort((a, b) => a.region.localeCompare(b.region));
        for (const item of release.regions) {
          const row = document.createElement("tr");
          appendText(row, "td", "", `#${item.rank}`);
          const movement = document.createElement("td");
          addMovement(movement, item);
          row.append(movement);
          appendText(row, "td", "region-cell", item.region);
          const action = document.createElement("td");
          makeLink(action, item, "↗");
          row.append(action);
          body.append(row);
        }
        table.append(body);
        card.append(table);
        results.append(card);
        }
        displayedReleases = Math.min(displayedReleases + batchSize, releases.length);
        results.querySelector(".load-more")?.remove();
        if (displayedReleases < releases.length) {
          const button = document.createElement("button");
          button.className = "view-button load-more";
          button.type = "button";
          button.textContent = `Show more releases (${displayedReleases} of ${releases.length})`;
          button.addEventListener("click", renderNextBatch);
          results.append(button);
        }
      };
      renderNextBatch();
    }

    function renderRegionView(items) {
      const regions = new Map();
      for (const item of items) {
        if (!regions.has(item.regionCode)) regions.set(item.regionCode, { name: item.region, items: [] });
        regions.get(item.regionCode).items.push(item);
      }
      const sortedRegions = [...regions.values()].sort((a, b) => a.name.localeCompare(b.name));
      if (!sortedRegions.length) return showEmpty();
      for (const region of sortedRegions) {
        const card = document.createElement("article");
        card.className = "chart-card";
        const heading = document.createElement("header");
        heading.className = "card-heading";
        const copy = document.createElement("div");
        copy.className = "heading-copy";
        appendText(copy, "h2", "card-title", region.name);
        appendText(copy, "p", "card-subtitle", "Apple storefront");
        heading.append(copy);
        appendText(heading, "span", "count-pill", `${region.items.length} ${region.items.length === 1 ? "release" : "releases"}`);
        card.append(heading);
        const table = document.createElement("table");
        table.className = "card-table";
        table.innerHTML = "<thead><tr><th scope=\"col\">Rank</th><th scope=\"col\">Movement</th><th scope=\"col\">Release</th><th scope=\"col\"><span class=\"sr-only\">Apple Music link</span></th></tr></thead>";
        const body = document.createElement("tbody");
        region.items.sort((a, b) => a.rank - b.rank);
        for (const item of region.items) {
          const row = document.createElement("tr");
          appendText(row, "td", "", `#${item.rank}`);
          const movement = document.createElement("td");
          addMovement(movement, item);
          row.append(movement);
          const track = document.createElement("td");
          track.className = "track-cell";
          const title = document.createElement("span");
          title.className = "track-name";
          title.textContent = item.title;
          track.append(title);
          appendText(track, "span", "track-artist", item.artist);
          row.append(track);
          const action = document.createElement("td");
          makeLink(action, item, "↗");
          row.append(action);
          body.append(row);
        }
        table.append(body);
        card.append(table);
        results.append(card);
      }
    }

    function showEmpty() {
      const empty = document.createElement("div");
      empty.className = "empty";
      appendText(empty, "strong", "", "No matching chart entries");
      appendText(empty, "span", "", "Try another artist or release name, or switch between Songs, Albums, and Music Videos.");
      results.append(empty);
    }

    function renderResults() {
      results.replaceChildren();
      if (!latestPayload) return;
      if (activeView === "release") renderReleaseView(latestPayload.items);
      else renderRegionView(latestPayload.items);
    }

    async function loadChart() {
      requestController?.abort();
      requestController = new AbortController();
      const currentController = requestController;
      const params = new URLSearchParams({ chart: activeChart, terms: isLiveFilter ? targetInput.value : "" });
      status.className = "status";
      status.textContent = "Refreshing current charts across Apple storefronts…";
      results.replaceChildren();
      try {
        const endpoint = isLiveFilter ? "/api/worldwide-chart/cached" : "/api/worldwide-chart";
        const response = await fetch(`${endpoint}?${params}`, { signal: currentController.signal });
        const payload = await response.json();
        if (!response.ok) throw new Error(payload.detail || "Could not load chart results.");
        if (currentController !== requestController) return;
        latestPayload = payload;
        renderResults();
        countLabel.textContent = `${payload.items.length} chart ${payload.items.length === 1 ? "entry" : "entries"} · ${payload.regionsAvailable} storefronts`;
        updatedLabel.textContent = `Updated ${new Date(payload.updatedAt).toLocaleString("en-US", { timeZone: "Asia/Seoul" })}`;
        status.className = "status";
        const chartStatus = payload.failedRegions
          ? `${payload.items.length} matching chart entries across ${payload.regionsAvailable} storefronts · ${payload.failedRegions} storefront feeds unavailable.`
          : `${payload.items.length} matching chart entries across ${payload.regionsAvailable} storefronts.`;
        status.textContent = payload.historySaved ? chartStatus : `${chartStatus} The latest history snapshot could not be saved.`;
      } catch (error) {
        if (error.name === "AbortError") return;
        latestPayload = null;
        if (isLiveFilter && error.message === "No chart scan is available yet. Select Scan all charts first.") {
          hasScanned = false;
          status.className = "status";
          status.textContent = "No cached scan is available yet. Select Scan all charts to capture all chart types and storefronts.";
          countLabel.textContent = "Ready to scan";
          return;
        }
        status.className = "status error";
        status.textContent = error.message || "Could not reach Apple’s chart feeds. Please try again.";
        const retry = document.createElement("button");
        retry.className = "view-button";
        retry.type = "button";
        retry.textContent = "Try again";
        retry.addEventListener("click", loadChart);
        results.append(retry);
      }
    }

    scanButton.addEventListener("click", async () => {
      scanButton.disabled = true;
      scanButton.textContent = "Scanning all charts…";
      status.className = "status";
      status.textContent = "Fetching songs, albums, and music videos across Apple storefronts. This can take a little while.";
      try {
        const response = await fetch("/api/scan", { method: "POST" });
        const payload = await response.json();
        if (!response.ok) {
          if (response.status === 429) {
            hasScanned = true;
            await loadChart();
            if (latestPayload) {
              status.textContent = `A full scan ran recently. Showing its cached results; you can scan again in about ${payload.detail.match(/about (\d+) seconds/)?.[1] || "a few"} seconds.`;
              return;
            }
          }
          throw new Error(payload.detail || "Could not scan all charts.");
        }
        hasScanned = true;
        countLabel.textContent = `Saved ${payload.chartTypes} chart types · ${payload.regionsSaved} storefronts`;
        await loadChart();
        if (payload.failedFeeds) {
          status.textContent += ` Full scan note: ${payload.failedFeeds} storefront feeds were unavailable.`;
        } else {
          status.textContent += ` Full scan saved ${payload.itemsSaved.toLocaleString()} chart entries across all chart types.`;
        }
      } catch (error) {
        status.className = "status error";
        status.textContent = error.message || "Could not complete the chart scan. Please try again.";
      } finally {
        scanButton.disabled = false;
        scanButton.textContent = "Scan all charts";
      }
    });

    document.querySelectorAll("[data-chart]").forEach((button) => {
      button.addEventListener("click", () => {
        activeChart = button.dataset.chart;
        document.querySelectorAll("[data-chart]").forEach((tab) => tab.setAttribute("aria-selected", String(tab === button)));
        loadChart();
      });
    });
    document.querySelectorAll("[data-view]").forEach((button) => {
      button.addEventListener("click", () => {
        activeView = button.dataset.view;
        document.querySelectorAll("[data-view]").forEach((view) => view.setAttribute("aria-pressed", String(view === button)));
        renderResults();
      });
    });
    targetInput.addEventListener("input", () => {
      clearTimeout(searchTimer);
      searchTimer = setTimeout(loadChart, 300);
    });

    if (isLiveFilter) {
      hasScanned = true;
      countLabel.textContent = "Checking for saved scan…";
    }
    loadChart();
  </script>
</body>
</html>"""
