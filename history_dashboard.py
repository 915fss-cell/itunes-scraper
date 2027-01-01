HISTORY_PAGE_HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#f5f7fb">
  <meta name="description" content="Browse saved daily iTunes chart snapshots from storefronts around the world.">
  <title>History · iTunes Charts</title>
  <style>
    :root {
      color-scheme: light;
      --canvas: #f5f7fb;
      --surface: #fff;
      --ink: #1d2942;
      --muted: #718099;
      --accent: #5965f2;
      --line: color-mix(in srgb, var(--muted) 22%, transparent);
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: var(--canvas);
      color: var(--ink);
    }
    * { box-sizing: border-box; }
    body { margin: 0; min-height: 100vh; background: var(--canvas); color: var(--ink); }
    button, input, select { font: inherit; }
    a:focus-visible, button:focus-visible, input:focus-visible, select:focus-visible, summary:focus-visible { outline: 3px solid var(--accent); outline-offset: 3px; }
    .site-header { border-bottom: 1px solid var(--line); background: var(--surface); }
    .site-header-inner { display: flex; align-items: center; justify-content: space-between; gap: 1rem; width: min(100% - 2rem, 1360px); min-height: 4.5rem; margin-inline: auto; }
    .site-brand { display: inline-flex; align-items: center; gap: .65rem; color: var(--ink); font-size: 1.05rem; font-weight: 750; letter-spacing: -.02em; text-decoration: none; white-space: nowrap; }
    .site-brand img { width: 2.25rem; height: 2.25rem; border-radius: 50%; object-fit: cover; }
    .site-nav { display: flex; align-items: center; gap: 1.25rem; }
    .site-nav a { color: var(--muted); font-size: .9rem; text-decoration: none; }
    .site-nav a[aria-current="page"], .site-nav a:hover { color: var(--accent); }
    main { width: min(100% - 2rem, 1120px); margin-inline: auto; padding: 3rem 0 4rem; }
    .eyebrow { margin: 0 0 .65rem; color: var(--accent); font-size: .76rem; font-weight: 750; letter-spacing: .15em; text-transform: uppercase; }
    h1 { margin: 0; font-size: clamp(2.3rem, 5vw, 4rem); font-weight: 760; letter-spacing: -.06em; line-height: 1.05; }
    .intro { max-width: 680px; margin: 1rem 0 2rem; color: var(--muted); font-size: 1.05rem; line-height: 1.55; }
    .filters { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)) auto; align-items: end; gap: 1rem; padding: 1.25rem; border: 1px solid var(--line); border-radius: .9rem; background: var(--surface); }
    .field { display: grid; gap: .4rem; min-width: 0; }
    label { color: var(--muted); font-size: .84rem; font-weight: 650; }
    select, input { width: 100%; min-height: 2.75rem; padding: .6rem .75rem; border: 1px solid var(--line); border-radius: .55rem; background: var(--surface); color: var(--ink); }
    .actions { display: flex; gap: .6rem; }
    .button { min-height: 2.75rem; padding: .65rem .9rem; border: 1px solid var(--accent); border-radius: .55rem; background: var(--accent); color: #fff; font-weight: 700; cursor: pointer; white-space: nowrap; }
    .button.secondary { background: var(--surface); color: var(--accent); }
    .button:disabled { cursor: wait; opacity: .65; }
    .status { min-height: 2.5rem; margin: 1rem 0; color: var(--muted); font-size: .92rem; line-height: 1.5; }
    .status.error { color: var(--ink); }
    .snapshots { display: grid; gap: .85rem; }
    .snapshot { overflow: hidden; border: 1px solid var(--line); border-radius: .9rem; background: var(--surface); }
    .snapshot-summary { display: flex; align-items: center; justify-content: space-between; gap: 1rem; padding: 1.1rem 1.25rem; }
    .snapshot h2 { margin: 0; font-size: 1.05rem; font-weight: 700; line-height: 1.4; }
    .snapshot-meta { margin: .25rem 0 0; color: var(--muted); font-size: .85rem; line-height: 1.5; }
    details > summary { flex: 0 0 auto; color: var(--accent); font-size: .9rem; font-weight: 650; cursor: pointer; }
    .table-wrap { overflow-x: auto; border-top: 1px solid var(--line); }
    table { width: 100%; border-collapse: collapse; text-align: left; }
    th, td { padding: .75rem 1.25rem; border-bottom: 1px solid var(--line); vertical-align: top; }
    th { color: var(--muted); font-size: .75rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; }
    td { font-size: .9rem; line-height: 1.45; }
    tbody tr:last-child td { border-bottom: 0; }
    td:first-child { width: 4.5rem; color: var(--accent); font-variant-numeric: tabular-nums; font-weight: 750; }
    .item-title { display: block; color: var(--ink); font-weight: 650; text-decoration: none; }
    .item-title:hover { color: var(--accent); text-decoration: underline; }
    .item-artist { display: block; margin-top: .15rem; color: var(--muted); font-size: .84rem; }
    .empty { padding: 2.5rem 1.25rem; border: 1px dashed var(--line); border-radius: .9rem; color: var(--muted); line-height: 1.55; text-align: center; }
    .load-more-wrap { display: flex; justify-content: center; padding-top: 1.25rem; }
    @media (max-width: 850px) { .filters { grid-template-columns: repeat(2, minmax(0, 1fr)); } .actions { grid-column: 1 / -1; } }
    @media (max-width: 600px) {
      .site-header-inner { flex-wrap: wrap; padding-block: .75rem; }
      .site-nav { width: 100%; justify-content: space-between; gap: .6rem; }
      main { width: min(100% - 1.25rem, 1120px); padding-top: 2rem; }
      .filters { grid-template-columns: 1fr; padding: 1rem; }
      .actions { grid-column: auto; }
      .actions .button { flex: 1; }
      .snapshot-summary { align-items: flex-start; }
      th, td { padding-inline: .8rem; }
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
        <a href="/history" aria-current="page">History</a>
      </nav>
    </div>
  </header>
  <main>
    <p class="eyebrow">Saved chart data</p>
    <h1>History</h1>
    <p class="intro">Daily snapshots are saved as charts are refreshed. Browse the stored songs, albums, and music videos by storefront and date.</p>
    <section class="filters" aria-label="Filter saved chart history">
      <div class="field">
        <label for="region">Storefront</label>
        <select id="region"><option value="">All storefronts</option></select>
      </div>
      <div class="field">
        <label for="chart">Chart type</label>
        <select id="chart">
          <option value="">All chart types</option>
          <option value="songs">Top songs</option>
          <option value="albums">Top albums</option>
          <option value="videos">Top music videos</option>
        </select>
      </div>
      <div class="field">
        <label for="date">Snapshot date</label>
        <input id="date" type="date">
      </div>
      <div class="actions">
        <button class="button" id="apply" type="button">Apply filters</button>
        <button class="button secondary" id="clear" type="button">Clear</button>
      </div>
    </section>
    <p class="status" id="status" role="status" aria-live="polite">Loading saved charts…</p>
    <section class="snapshots" id="snapshots" aria-label="Saved chart snapshots"></section>
    <div class="load-more-wrap"><button class="button secondary" id="load-more" type="button" hidden>Load older snapshots</button></div>
  </main>
  <script>
    const regionSelect = document.querySelector("#region");
    const chartSelect = document.querySelector("#chart");
    const dateInput = document.querySelector("#date");
    const status = document.querySelector("#status");
    const snapshotList = document.querySelector("#snapshots");
    const loadMoreButton = document.querySelector("#load-more");
    const PAGE_SIZE = 20;
    let offset = 0;
    let requestController = null;
    let isLoading = false;

    function addText(parent, tag, className, text) {
      const element = document.createElement(tag);
      if (className) element.className = className;
      element.textContent = text;
      parent.append(element);
      return element;
    }

    function safeHttpsUrl(value) {
      if (typeof value !== "string") return "";
      try {
        const url = new URL(value);
        return url.protocol === "https:" ? url.href : "";
      } catch {
        return "";
      }
    }

    function chartLabel(chart) {
      return { songs: "Top songs", albums: "Top albums", videos: "Top music videos" }[chart] || "Chart";
    }

    function renderSnapshot(snapshot) {
      const article = document.createElement("article");
      article.className = "snapshot";
      const summary = document.createElement("div");
      summary.className = "snapshot-summary";
      const heading = document.createElement("div");
      addText(heading, "h2", "", `${snapshot.region} · ${chartLabel(snapshot.chart)}`);
      const fetchedAt = new Date(snapshot.fetchedAt);
      const formattedTime = Number.isNaN(fetchedAt.getTime()) ? "" : fetchedAt.toLocaleString();
      addText(heading, "p", "snapshot-meta", `${snapshot.date}${formattedTime ? ` · Refreshed ${formattedTime}` : ""} · ${snapshot.itemCount} entries`);
      summary.append(heading);
      const details = document.createElement("details");
      const summaryLabel = document.createElement("summary");
      summaryLabel.textContent = "View entries";
      details.append(summaryLabel);
      article.append(summary, details);

      const tableWrap = document.createElement("div");
      tableWrap.className = "table-wrap";
      const table = document.createElement("table");
      const thead = document.createElement("thead");
      const headerRow = document.createElement("tr");
      for (const label of ["Rank", "Release", "Artist"]) addText(headerRow, "th", "", label).scope = "col";
      thead.append(headerRow);
      table.append(thead);
      const body = document.createElement("tbody");
      for (const item of snapshot.items) {
        const row = document.createElement("tr");
        addText(row, "td", "", `#${item.rank}`);
        const titleCell = document.createElement("td");
        const safeLink = safeHttpsUrl(item.link);
        if (safeLink) {
          const link = addText(titleCell, "a", "item-title", item.title);
          link.href = safeLink;
          link.target = "_blank";
          link.rel = "noopener noreferrer";
        } else {
          addText(titleCell, "span", "item-title", item.title);
        }
        row.append(titleCell);
        addText(row, "td", "item-artist", item.artist);
        body.append(row);
      }
      table.append(body);
      tableWrap.append(table);
      details.append(tableWrap);
      return article;
    }

    async function loadHistory(reset = true) {
      if (isLoading) {
        requestController?.abort();
      }
      requestController?.abort();
      requestController = new AbortController();
      const currentController = requestController;
      if (reset) {
        offset = 0;
        snapshotList.replaceChildren();
      }
      isLoading = true;
      loadMoreButton.disabled = true;
      status.className = "status";
      status.textContent = "Loading saved chart snapshots…";
      const params = new URLSearchParams({ limit: String(PAGE_SIZE), offset: String(offset) });
      if (regionSelect.value) params.set("region", regionSelect.value);
      if (chartSelect.value) params.set("chart", chartSelect.value);
      if (dateInput.value) params.set("date", dateInput.value);

      try {
        const response = await fetch(`/api/history?${params}`, { signal: currentController.signal });
        const payload = await response.json();
        if (!response.ok) throw new Error(payload.detail || "Could not load saved chart history.");
        if (currentController !== requestController) return;
        for (const snapshot of payload.snapshots) snapshotList.append(renderSnapshot(snapshot));
        offset += payload.snapshots.length;
        if (reset && payload.total === 0) {
          const empty = document.createElement("div");
          empty.className = "empty";
          addText(empty, "strong", "", "No snapshots saved yet");
          addText(empty, "span", "", "Refresh a chart or open Live filter to start collecting daily history.");
          snapshotList.append(empty);
        }
        status.textContent = `${offset} of ${payload.total} saved ${payload.total === 1 ? "snapshot" : "snapshots"}`;
        loadMoreButton.hidden = offset >= payload.total;
      } catch (error) {
        if (error.name === "AbortError") return;
        status.className = "status error";
        status.textContent = error.message || "Could not load saved chart history. Please try again.";
        loadMoreButton.hidden = true;
      } finally {
        if (currentController === requestController) {
          isLoading = false;
          loadMoreButton.disabled = false;
        }
      }
    }

    document.querySelector("#apply").addEventListener("click", () => loadHistory(true));
    document.querySelector("#clear").addEventListener("click", () => {
      regionSelect.value = "";
      chartSelect.value = "";
      dateInput.value = "";
      loadHistory(true);
    });
    loadMoreButton.addEventListener("click", () => loadHistory(false));

    fetch("/api/regions")
      .then((response) => response.json())
      .then((payload) => {
        for (const [name, code] of Object.entries(payload.regions)) {
          const option = document.createElement("option");
          option.value = code;
          option.textContent = name;
          regionSelect.append(option);
        }
        loadHistory();
      })
      .catch(() => {
        status.className = "status error";
        status.textContent = "Could not load storefronts. Refresh the page to try again.";
      });
  </script>
</body>
</html>"""
