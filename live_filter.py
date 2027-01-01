LIVE_FILTER_HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#101923">
  <meta name="description" content="Filter current iTunes song charts by artist or song title.">
  <title>Live Filter · iTunes Charts Worldwide</title>
  <style>
    :root { color-scheme: dark; font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: #101923; color: #f2f5f7; }
    * { box-sizing: border-box; }
    body { margin: 0; min-height: 100vh; background: #101923; color: #f2f5f7; }
    button, input, select, textarea { font: inherit; }
    .layout { display: grid; grid-template-columns: 300px minmax(0, 1fr); min-height: 100vh; }
    aside { padding: 2rem 1.5rem; background: #17232e; }
    main { width: min(100%, 1320px); padding: 2.7rem clamp(1.5rem, 5vw, 5rem); }
    .site-nav { display: flex; gap: 1.25rem; margin-bottom: 2rem; }
    .site-nav a { color: #aab7c1; font-size: .92rem; text-decoration: none; }
    .site-nav a[aria-current="page"] { color: #c3ed45; }
    .site-nav a:hover { color: #f2f5f7; }
    .eyebrow { color: #c3ed45; font-size: .76rem; font-weight: 750; letter-spacing: .17em; text-transform: uppercase; }
    label { display: block; margin: 1.5rem 0 .5rem; color: #aab7c1; font-size: .9rem; }
    select, textarea { width: 100%; padding: .8rem; border: 1px solid #aab7c1; border-radius: .55rem; background: #17232e; color: #f2f5f7; }
    textarea { min-height: 8rem; resize: vertical; line-height: 1.5; }
    button, select, textarea { font-size: 1rem; }
    button:focus-visible, select:focus-visible, textarea:focus-visible, a:focus-visible { outline: 2px solid #c3ed45; outline-offset: 3px; }
    h1 { margin: .5rem 0 1rem; font-size: clamp(2.5rem, 6vw, 4.5rem); font-weight: 780; letter-spacing: -.065em; line-height: 1.02; }
    .intro, .hint { color: #aab7c1; line-height: 1.55; }
    .intro { max-width: 680px; font-size: 1.08rem; }
    .hint { margin-top: 1rem; font-size: .9rem; }
    .filter-actions { display: flex; flex-wrap: wrap; gap: .75rem; align-items: center; margin-top: 1rem; }
    .button { min-height: 2.75rem; padding: .65rem 1rem; border: 1px solid #c3ed45; border-radius: .45rem; background: #c3ed45; color: #101923; font-weight: 700; cursor: pointer; }
    .button.secondary { background: transparent; color: #c3ed45; }
    .button:disabled { cursor: wait; opacity: .65; }
    .status { min-height: 2.5rem; padding-top: 1rem; color: #aab7c1; font-size: .9rem; }
    .status.error { color: #f2f5f7; }
    .chart-list { display: grid; }
    .chart-item { display: grid; grid-template-columns: 76px minmax(0, 1fr); gap: 1rem; align-items: center; padding: 1rem 0; border-top: 1px solid #aab7c1; }
    .artwork { width: 76px; height: 76px; border-radius: .5rem; object-fit: cover; background: #17232e; }
    .rank { margin-right: .5rem; color: #c3ed45; font-variant-numeric: tabular-nums; font-weight: 750; }
    .title { color: #f2f5f7; font-weight: 650; line-height: 1.4; }
    .artist { margin-top: .3rem; color: #aab7c1; font-size: .9rem; line-height: 1.5; }
    .store-link { display: inline-block; margin-top: .55rem; color: #c3ed45; font-size: .9rem; text-decoration: none; }
    .store-link:hover { color: #f2f5f7; text-decoration: underline; }
    @media (max-width: 700px) {
      .layout { grid-template-columns: 1fr; }
      aside { padding: 1.25rem; }
      label { margin-top: 1rem; }
      main { padding: 1.75rem 1.25rem; }
    }
    @media (prefers-reduced-motion: reduce) { *, *::before, *::after { scroll-behavior: auto !important; } }
  </style>
</head>
<body>
  <div class="layout">
    <aside aria-label="Live chart filters">
      <p class="eyebrow">Your live filter</p>
      <label for="region">Country or region</label>
      <select id="region" name="region" aria-label="Country or region"></select>
      <label for="terms">Artists or songs</label>
      <textarea id="terms" name="terms" placeholder="Artist names or song titles" aria-describedby="filter-hint">Felix
Unfair
Olivia Rodrigo
ILLIT</textarea>
      <p class="hint" id="filter-hint">Enter one or more artist names or song titles, separated by commas or new lines. Matching updates as you type.</p>
      <div class="filter-actions">
        <button class="button" id="refresh" type="button">Refresh chart</button>
        <button class="button secondary" id="clear" type="button">Clear filters</button>
      </div>
    </aside>
    <main>
      <nav class="site-nav" aria-label="Main navigation">
        <a href="/">Charts</a>
        <a href="/live-filter" aria-current="page">Live filter</a>
      </nav>
      <p class="eyebrow">Apple · iTunes Store</p>
      <h1>Follow your<br>favorites.</h1>
      <p class="intro">See where your chosen artists and songs appear in the current <strong id="region-name">Australia</strong> Top Songs chart.</p>
      <p class="status" id="status" role="status" aria-live="polite">Loading storefronts…</p>
      <section class="chart-list" id="chart-list" aria-label="Matching chart entries"></section>
    </main>
  </div>
  <script>
    const regionSelect = document.querySelector("#region");
    const regionName = document.querySelector("#region-name");
    const termsInput = document.querySelector("#terms");
    const chartList = document.querySelector("#chart-list");
    const status = document.querySelector("#status");
    const refreshButton = document.querySelector("#refresh");
    const clearButton = document.querySelector("#clear");
    let chartItems = [];

    function addText(parent, tag, className, text) {
      const element = document.createElement(tag);
      if (className) element.className = className;
      element.textContent = text;
      parent.append(element);
      return element;
    }

    function getTerms() {
      return termsInput.value
        .split(/[\n,]+/)
        .map((term) => term.trim().toLocaleLowerCase())
        .filter(Boolean);
    }

    function renderItems() {
      chartList.replaceChildren();
      const terms = getTerms();
      if (!terms.length) {
        status.className = "status";
        status.textContent = "Enter an artist or song to see matching chart results.";
        return;
      }

      const matches = chartItems.filter((item) => {
        const searchableText = `${item.title} ${item.artist}`.toLocaleLowerCase();
        return terms.some((term) => searchableText.includes(term));
      });

      status.className = "status";
      status.textContent = matches.length
        ? `${matches.length} matching ${matches.length === 1 ? "entry" : "entries"} · ${regionName.textContent} storefront`
        : `No matches in the current chart for ${regionName.textContent}.`;

      for (const item of matches) {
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
      if (!region) return;
      regionName.textContent = regionSelect.options[regionSelect.selectedIndex]?.textContent || "selected region";
      status.className = "status";
      status.textContent = "Refreshing Apple’s chart…";
      chartList.replaceChildren();
      refreshButton.disabled = true;
      const query = new URLSearchParams({ region, chart: "songs", limit: "100" });
      try {
        const response = await fetch(`/api/chart?${query}`);
        const payload = await response.json();
        if (!response.ok) throw new Error(payload.detail || "Could not load the chart.");
        chartItems = payload.items;
        renderItems();
      } catch (error) {
        chartItems = [];
        status.className = "status error";
        status.textContent = error.message || "Could not reach Apple’s chart feed. Please try again.";
      } finally {
        refreshButton.disabled = false;
      }
    }

    termsInput.addEventListener("input", renderItems);
    regionSelect.addEventListener("change", loadChart);
    refreshButton.addEventListener("click", loadChart);
    clearButton.addEventListener("click", () => {
      termsInput.value = "";
      renderItems();
      termsInput.focus();
    });

    fetch("/api/regions")
      .then((response) => response.json())
      .then((data) => {
        for (const [name, code] of Object.entries(data.regions)) {
          const option = document.createElement("option");
          option.value = code;
          option.textContent = name;
          if (name === "Australia") option.selected = true;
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
