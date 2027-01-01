HISTORY_PAGE_HTML = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#f5f7fb">
  <meta name="description" content="Browse hourly saved iTunes chart snapshots on a calendar.">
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
      font-synthesis: none;
      text-rendering: optimizeLegibility;
    }
    * { box-sizing: border-box; }
    body { margin: 0; min-height: 100vh; background: var(--canvas); color: var(--ink); }
    button { font: inherit; }
    a:focus-visible, button:focus-visible { outline: 3px solid var(--accent); outline-offset: 3px; }
    .site-header { border-bottom: 1px solid var(--line); background: var(--surface); }
    .site-header-inner { display: flex; align-items: center; justify-content: space-between; gap: 1rem; width: min(100% - 2rem, 1440px); min-height: 4.5rem; margin-inline: auto; }
    .site-brand { display: inline-flex; align-items: center; gap: .65rem; color: var(--ink); font-size: 1.05rem; font-weight: 750; letter-spacing: -.02em; text-decoration: none; white-space: nowrap; }
    .site-brand img { width: 2.25rem; height: 2.25rem; border-radius: 50%; object-fit: cover; }
    .site-nav { display: flex; align-items: center; gap: 1.25rem; }
    .site-nav a { color: var(--muted); font-size: .9rem; text-decoration: none; }
    .site-nav a[aria-current="page"], .site-nav a:hover { color: var(--accent); }
    main { width: min(100% - 2rem, 1440px); margin-inline: auto; padding: 2.5rem 0 4rem; }
    .eyebrow { margin: 0 0 .65rem; color: var(--accent); font-size: .76rem; font-weight: 750; letter-spacing: .15em; text-transform: uppercase; }
    h1 { margin: 0; font-size: clamp(2.3rem, 5vw, 4rem); font-weight: 760; letter-spacing: -.06em; line-height: 1.05; }
    .intro { max-width: 720px; margin: 1rem 0 1.75rem; color: var(--muted); font-size: 1.02rem; line-height: 1.55; }
    .calendar-panel { padding: clamp(1rem, 2.5vw, 2rem); border: 1px solid var(--line); border-radius: 1rem; background: var(--surface); }
    .calendar-heading { display: flex; align-items: center; justify-content: space-between; gap: 1rem; margin-bottom: 1.25rem; }
    .calendar-heading h2 { margin: 0; font-size: clamp(1.25rem, 2vw, 1.65rem); font-weight: 720; letter-spacing: -.035em; }
    .month-actions { display: flex; gap: .55rem; }
    .icon-button { display: grid; place-items: center; width: 2.65rem; height: 2.65rem; border: 1px solid var(--line); border-radius: .65rem; background: var(--surface); color: var(--ink); font-size: 1.15rem; cursor: pointer; }
    .icon-button:hover:not(:disabled) { border-color: var(--accent); color: var(--accent); }
    .icon-button:disabled { opacity: .38; cursor: not-allowed; }
    .weekdays, .calendar-grid { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: .45rem; }
    .weekday { padding: .55rem .25rem; color: var(--muted); font-size: .76rem; font-weight: 700; text-align: center; text-transform: uppercase; }
    .day { position: relative; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: .35rem; min-height: clamp(3.25rem, 6.4vw, 5.15rem); border: 1px solid transparent; border-radius: .75rem; background: transparent; color: var(--muted); font-size: .95rem; font-variant-numeric: tabular-nums; cursor: not-allowed; }
    .day.has-data { border-color: color-mix(in srgb, var(--accent) 20%, var(--line)); background: color-mix(in srgb, var(--accent) 8%, var(--surface)); color: var(--ink); font-weight: 700; cursor: pointer; }
    .day.has-data:hover { border-color: var(--accent); background: color-mix(in srgb, var(--accent) 13%, var(--surface)); }
    .day[aria-pressed="true"] { border-color: var(--accent); background: var(--accent); color: var(--surface); }
    .day-count { color: var(--accent); font-size: .65rem; font-weight: 700; letter-spacing: .02em; white-space: nowrap; }
    .day[aria-pressed="true"] .day-count { color: var(--surface); }
    .calendar-legend { display: flex; align-items: center; gap: .55rem; margin: 1rem 0 0; color: var(--muted); font-size: .84rem; }
    .legend-dot { width: .55rem; height: .55rem; border-radius: 50%; background: var(--accent); }
    .selection { margin-top: 1.25rem; }
    .selection[hidden] { display: none; }
    .selection-title { margin: 0 0 .75rem; color: var(--ink); font-size: 1rem; font-weight: 700; }
    .chart-options { display: flex; flex-wrap: wrap; gap: .65rem; }
    .chart-button, .view-button { min-height: 2.7rem; padding: .6rem .9rem; border: 1px solid var(--line); border-radius: .65rem; background: var(--surface); color: var(--ink); font-size: .9rem; font-weight: 650; cursor: pointer; }
    .chart-button:hover:not(:disabled), .view-button:hover { border-color: var(--accent); color: var(--accent); }
    .chart-button[aria-pressed="true"], .view-button[aria-pressed="true"] { border-color: var(--accent); background: var(--accent); color: var(--surface); }
    .chart-button:disabled { opacity: .42; cursor: not-allowed; }
    .hours-wrap { margin-top: 1.5rem; }
    .hours-heading { display: flex; align-items: baseline; justify-content: space-between; gap: .75rem; margin-bottom: .7rem; }
    .hours-heading h3 { margin: 0; font-size: .98rem; font-weight: 700; }
    .timezone { color: var(--muted); font-size: .8rem; }
    .hours { display: grid; grid-template-columns: repeat(12, minmax(0, 1fr)); gap: .5rem; }
    .hour { min-height: 2.6rem; border: 1px solid var(--line); border-radius: .55rem; background: var(--surface); color: var(--muted); font-size: .78rem; font-variant-numeric: tabular-nums; cursor: not-allowed; }
    .hour.available { border-color: color-mix(in srgb, var(--accent) 32%, var(--line)); background: color-mix(in srgb, var(--accent) 8%, var(--surface)); color: var(--accent); font-weight: 700; cursor: pointer; }
    .hour.available:hover { border-color: var(--accent); }
    .hour[aria-pressed="true"] { background: var(--accent); color: var(--surface); }
    .times-wrap { margin-top: 1rem; }
    .times-heading { margin: 0 0 .7rem; font-size: .98rem; font-weight: 700; }
    .times { display: flex; flex-wrap: wrap; gap: .55rem; }
    .time-button { min-height: 2.6rem; padding: .55rem .8rem; border: 1px solid color-mix(in srgb, var(--accent) 32%, var(--line)); border-radius: .55rem; background: color-mix(in srgb, var(--accent) 8%, var(--surface)); color: var(--accent); font-size: .84rem; font-variant-numeric: tabular-nums; font-weight: 700; cursor: pointer; }
    .time-button:hover { border-color: var(--accent); }
    .time-button[aria-pressed="true"] { background: var(--accent); color: var(--surface); }
    .status { min-height: 2.3rem; margin: 1rem 0; color: var(--muted); font-size: .9rem; line-height: 1.5; }
    .status.error { color: var(--ink); }
    .results-toolbar { display: flex; align-items: center; justify-content: space-between; gap: 1rem; margin: 1.25rem 0 .9rem; }
    .results-toolbar h2 { margin: 0; font-size: 1.15rem; font-weight: 720; letter-spacing: -.025em; }
    .view-switch { display: inline-flex; gap: .35rem; }
    .view-button { min-height: 2.35rem; padding: .45rem .75rem; font-size: .82rem; }
    .results { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); align-items: start; gap: 1rem; }
    .chart-card { overflow: hidden; border: 1px solid var(--line); border-radius: .9rem; background: var(--surface); }
    .card-heading { display: flex; align-items: center; gap: .75rem; min-height: 4.6rem; padding: .8rem .9rem; border-bottom: 1px solid var(--line); }
    .artwork { flex: 0 0 2.8rem; width: 2.8rem; height: 2.8rem; border-radius: .6rem; object-fit: cover; background: var(--canvas); }
    .heading-copy { min-width: 0; flex: 1; }
    .card-title { overflow: hidden; margin: 0; color: var(--ink); font-size: .94rem; font-weight: 700; line-height: 1.35; text-overflow: ellipsis; white-space: nowrap; }
    .card-subtitle { overflow: hidden; margin: .15rem 0 0; color: var(--muted); font-size: .8rem; line-height: 1.4; text-overflow: ellipsis; white-space: nowrap; }
    .count-pill { flex: 0 0 auto; padding: .3rem .48rem; border-radius: .5rem; background: color-mix(in srgb, var(--accent) 8%, var(--surface)); color: var(--accent); font-size: .74rem; font-weight: 700; white-space: nowrap; }
    .card-table { width: 100%; border-collapse: collapse; text-align: left; }
    .card-table th { padding: .55rem .8rem; color: var(--muted); font-size: .68rem; font-weight: 700; letter-spacing: .09em; text-transform: uppercase; }
    .card-table td { padding: .62rem .8rem; border-top: 1px solid var(--line); color: var(--ink); font-size: .83rem; line-height: 1.4; }
    .card-table td:first-child { width: 3.8rem; font-weight: 700; font-variant-numeric: tabular-nums; }
    .card-table td:last-child { width: 2.7rem; text-align: right; }
    .movement { color: var(--accent); font-size: .76rem; font-weight: 700; white-space: nowrap; }
    .movement.neutral { color: var(--muted); font-weight: 550; }
    .track-cell { min-width: 0; }
    .track-name { display: block; overflow: hidden; color: var(--ink); font-weight: 650; text-decoration: none; text-overflow: ellipsis; white-space: nowrap; }
    .track-artist { display: block; overflow: hidden; margin-top: .12rem; color: var(--muted); font-size: .75rem; text-overflow: ellipsis; white-space: nowrap; }
    .outbound { color: var(--accent); text-decoration: none; white-space: nowrap; }
    .empty { grid-column: 1 / -1; padding: 2.5rem 1.25rem; border: 1px dashed var(--line); border-radius: .9rem; color: var(--muted); line-height: 1.55; text-align: center; }
    .empty strong { display: block; margin-bottom: .3rem; color: var(--ink); }
    @media (max-width: 1000px) { .results { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
    @media (max-width: 720px) {
      .site-header-inner { flex-wrap: wrap; padding-block: .75rem; }
      .site-nav { width: 100%; justify-content: space-between; gap: .6rem; }
      main { width: min(100% - 1.25rem, 1440px); padding-top: 1.6rem; }
      .weekdays, .calendar-grid { gap: .2rem; }
      .day { min-height: 3.2rem; border-radius: .55rem; font-size: .86rem; }
      .day-count { font-size: .58rem; }
      .hours { grid-template-columns: repeat(6, minmax(0, 1fr)); gap: .4rem; }
      .results { grid-template-columns: 1fr; }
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
    <p class="eyebrow">Snapshots from across storefronts</p>
    <h1>Chart history</h1>
    <p class="intro">Choose a highlighted day and chart, then an hour to reveal its saved snapshot times. Select a time to compare worldwide rankings with each release&apos;s previous saved update for that storefront.</p>

    <section class="calendar-panel" aria-labelledby="month-title">
      <div class="calendar-heading">
        <h2 id="month-title">Loading calendar…</h2>
        <div class="month-actions">
          <button class="icon-button" id="previous-month" type="button" aria-label="Previous month">‹</button>
          <button class="icon-button" id="next-month" type="button" aria-label="Next month">›</button>
        </div>
      </div>
      <div class="weekdays" aria-hidden="true">
        <span class="weekday">Mon</span><span class="weekday">Tue</span><span class="weekday">Wed</span><span class="weekday">Thu</span><span class="weekday">Fri</span><span class="weekday">Sat</span><span class="weekday">Sun</span>
      </div>
      <div class="calendar-grid" id="calendar" role="group" aria-label="Days in selected month"></div>
      <p class="calendar-legend"><span class="legend-dot" aria-hidden="true"></span>Saved chart data</p>
    </section>

    <section class="selection" id="chart-selection" aria-labelledby="selection-title" hidden>
      <h2 class="selection-title" id="selection-title">Choose a chart for <span id="selected-date-label"></span></h2>
      <div class="chart-options" role="group" aria-label="Choose chart">
        <button class="chart-button" type="button" data-chart="songs">Top songs</button>
        <button class="chart-button" type="button" data-chart="albums">Top albums</button>
        <button class="chart-button" type="button" data-chart="videos">Top music videos</button>
      </div>
      <div class="hours-wrap" id="hours-wrap" hidden>
        <div class="hours-heading"><h3>Choose an hour</h3><span class="timezone">KST · 24-hour time</span></div>
        <div class="hours" id="hours" role="group" aria-label="Available snapshot hours"></div>
        <div class="times-wrap" id="times-wrap" hidden>
          <h4 class="times-heading">Choose a snapshot time</h4>
          <div class="times" id="times" role="group" aria-label="Available snapshot times"></div>
        </div>
      </div>
    </section>

    <p class="status" id="status" role="status" aria-live="polite">Loading saved chart days…</p>
    <section id="chart-results" aria-live="polite" aria-label="Saved chart result"></section>
  </main>
  <script>
    const monthTitle = document.querySelector("#month-title");
    const calendar = document.querySelector("#calendar");
    const selection = document.querySelector("#chart-selection");
    const selectedDateLabel = document.querySelector("#selected-date-label");
    const chartButtons = [...document.querySelectorAll("[data-chart]")];
    const hoursWrap = document.querySelector("#hours-wrap");
    const hoursList = document.querySelector("#hours");
    const timesWrap = document.querySelector("#times-wrap");
    const timesList = document.querySelector("#times");
    const status = document.querySelector("#status");
    const results = document.querySelector("#chart-results");
    const previousMonthButton = document.querySelector("#previous-month");
    const nextMonthButton = document.querySelector("#next-month");
    const chartLabels = { songs: "Top songs", albums: "Top albums", videos: "Top music videos" };
    const chartKeys = Object.keys(chartLabels);
    let visibleYear;
    let visibleMonth;
    let daysWithData = {};
    let latestDate = null;
    let selectedDate = null;
    let selectedChart = null;
    let selectedHour = null;
    let selectedMinute = null;
    let selectedSnapshotTime = null;
    let requestController = null;
    let resultItems = [];
    let resultSnapshots = [];
    let activeView = "release";

    function addText(parent, tag, className, text) {
      const element = document.createElement(tag);
      if (className) element.className = className;
      element.textContent = text;
      parent.append(element);
      return element;
    }

    function dateKey(year, month, day) {
      return `${year}-${String(month).padStart(2, "0")}-${String(day).padStart(2, "0")}`;
    }

    function formatDay(value) {
      return new Date(`${value}T12:00:00Z`).toLocaleDateString(undefined, {
        weekday: "long", year: "numeric", month: "long", day: "numeric", timeZone: "Asia/Seoul"
      });
    }

    function resetSelection() {
      selectedDate = null;
      selectedChart = null;
      selectedHour = null;
      selectedMinute = null;
      selectedSnapshotTime = null;
      selection.hidden = true;
      hoursWrap.hidden = true;
      timesWrap.hidden = true;
      results.replaceChildren();
      resultItems = [];
      resultSnapshots = [];
    }

    function renderCalendar() {
      const monthDate = new Date(Date.UTC(visibleYear, visibleMonth - 1, 1));
      const monthName = monthDate.toLocaleDateString(undefined, { month: "long", year: "numeric", timeZone: "Asia/Seoul" });
      monthTitle.textContent = monthName;
      previousMonthButton.disabled = visibleYear <= 2000 && visibleMonth <= 1;
      nextMonthButton.disabled = latestDate !== null && (visibleYear > Number(latestDate.slice(0, 4)) || (visibleYear === Number(latestDate.slice(0, 4)) && visibleMonth >= Number(latestDate.slice(5, 7))));
      calendar.replaceChildren();
      const firstWeekday = (monthDate.getUTCDay() + 6) % 7;
      const daysInMonth = new Date(Date.UTC(visibleYear, visibleMonth, 0)).getUTCDate();
      for (let index = 0; index < firstWeekday; index += 1) {
        const spacer = document.createElement("span");
        spacer.setAttribute("aria-hidden", "true");
        calendar.append(spacer);
      }
      for (let day = 1; day <= daysInMonth; day += 1) {
        const key = dateKey(visibleYear, visibleMonth, day);
        const chartAvailability = daysWithData[key] || {};
        const availableCharts = chartKeys.filter((chart) => Array.isArray(chartAvailability[chart]) && chartAvailability[chart].length);
        const button = document.createElement("button");
        button.type = "button";
        button.className = `day${availableCharts.length ? " has-data" : ""}`;
        button.textContent = String(day);
        button.disabled = availableCharts.length === 0;
        button.setAttribute("aria-pressed", String(selectedDate === key));
        button.setAttribute("aria-label", availableCharts.length ? `${formatDay(key)}, ${availableCharts.length} ${availableCharts.length === 1 ? "chart" : "charts"} saved` : formatDay(key));
        if (availableCharts.length) {
          const count = addText(button, "span", "day-count", `${availableCharts.length} ${availableCharts.length === 1 ? "chart" : "charts"}`);
          count.setAttribute("aria-hidden", "true");
        }
        button.addEventListener("click", () => chooseDate(key));
        calendar.append(button);
      }
    }

    function chooseDate(value) {
      requestController?.abort();
      resetSelection();
      selectedDate = value;
      selectedDateLabel.textContent = formatDay(value);
      selection.hidden = false;
      const available = daysWithData[value] || {};
      for (const button of chartButtons) {
        const hours = available[button.dataset.chart] || [];
        button.disabled = hours.length === 0;
        button.setAttribute("aria-pressed", "false");
        button.title = hours.length ? `${hours.length} saved KST ${hours.length === 1 ? "hour" : "hours"}` : "No snapshots saved for this chart on this day";
      }
      renderCalendar();
      status.textContent = "Choose a chart to see its saved hours.";
    }

    function chooseChart(chart) {
      requestController?.abort();
      selectedChart = chart;
      selectedHour = null;
      selectedMinute = null;
      selectedSnapshotTime = null;
      timesWrap.hidden = true;
      results.replaceChildren();
      resultItems = [];
      resultSnapshots = [];
      chartButtons.forEach((button) => button.setAttribute("aria-pressed", String(button.dataset.chart === chart)));
      const availableHours = daysWithData[selectedDate]?.[chart] || [];
      hoursWrap.hidden = false;
      hoursList.replaceChildren();
      for (let hour = 0; hour < 24; hour += 1) {
        const button = document.createElement("button");
        button.type = "button";
        button.className = `hour${availableHours.includes(hour) ? " available" : ""}`;
        button.textContent = `${String(hour).padStart(2, "0")}:00`;
        button.disabled = !availableHours.includes(hour);
        button.setAttribute("aria-pressed", "false");
        button.setAttribute("aria-label", `${String(hour).padStart(2, "0")}:00 KST${button.disabled ? ", no saved data" : ", saved data available"}`);
        button.addEventListener("click", () => loadSnapshotTimes(hour));
        hoursList.append(button);
      }
      status.textContent = `${availableHours.length} saved ${availableHours.length === 1 ? "hour" : "hours"} for ${chartLabels[chart]}.`;
    }

    function addMovement(parent, item, hasPreviousSnapshot = item.hasPreviousSnapshot) {
      const movement = document.createElement("span");
      movement.className = "movement";
      if (!hasPreviousSnapshot) {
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
      parent.append(movement);
    }

    function safeHttpsUrl(value) {
      if (typeof value !== "string") return "";
      try {
        const url = new URL(value);
        return url.protocol === "https:" ? url.href : "";
      } catch { return ""; }
    }

    function makeTable(headers) {
      const table = document.createElement("table");
      table.className = "card-table";
      const head = document.createElement("thead");
      const row = document.createElement("tr");
      for (const header of headers) addText(row, "th", "", header).scope = "col";
      head.append(row);
      table.append(head);
      const body = document.createElement("tbody");
      table.append(body);
      return { table, body };
    }

    function makeCard(title, subtitle, count) {
      const card = document.createElement("article");
      card.className = "chart-card";
      const heading = document.createElement("header");
      heading.className = "card-heading";
      const copy = document.createElement("div");
      copy.className = "heading-copy";
      addText(copy, "h2", "card-title", title);
      addText(copy, "p", "card-subtitle", subtitle);
      heading.append(copy);
      addText(heading, "span", "count-pill", count);
      card.append(heading);
      return card;
    }

    function addOutboundLink(cell, item) {
      const href = safeHttpsUrl(item.link);
      if (!href) return;
      const link = addText(cell, "a", "outbound", "↗");
      link.href = href;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      link.setAttribute("aria-label", `Open ${item.title} by ${item.artist} in Apple Music`);
    }

    function renderReleaseView(target) {
      const releases = new Map();
      for (const item of resultItems) {
        const key = item.itemId || `${item.title.toLocaleLowerCase()}|${item.artist.toLocaleLowerCase()}`;
        if (!releases.has(key)) releases.set(key, { ...item, regions: [] });
        const release = releases.get(key);
        if (!release.regions.some((entry) => entry.regionCode === item.regionCode)) release.regions.push(item);
      }
      const sorted = [...releases.values()].sort((a, b) => a.title.localeCompare(b.title));
      if (!sorted.length) return renderEmpty(target, "No chart entries saved", "There are no saved items for this snapshot time.");
      for (const release of sorted) {
        release.regions.sort((a, b) => a.region.localeCompare(b.region));
        const card = makeCard(release.title, release.artist, `${release.regions.length} ${release.regions.length === 1 ? "region" : "regions"}`);
        if (release.image) {
          const image = document.createElement("img");
          image.className = "artwork";
          image.src = safeHttpsUrl(release.image);
          image.alt = "";
          image.loading = "lazy";
          card.querySelector(".card-heading").prepend(image);
        }
        const { table, body } = makeTable(["Rank", "Movement", "Country", ""]);
        for (const item of release.regions) {
          const row = document.createElement("tr");
          addText(row, "td", "", `#${item.rank}`);
          const movement = document.createElement("td");
          addMovement(movement, item);
          row.append(movement);
          addText(row, "td", "", item.region);
          const action = document.createElement("td");
          addOutboundLink(action, item);
          row.append(action);
          body.append(row);
        }
        card.append(table);
        target.append(card);
      }
    }

    function renderRegionView(target) {
      if (!resultSnapshots.length) return renderEmpty(target, "No chart entries saved", "There are no saved items for this chart and hour.");
      const snapshots = [...resultSnapshots].sort((a, b) => a.region.localeCompare(b.region));
      for (const snapshot of snapshots) {
        const card = makeCard(snapshot.region, "Apple storefront", `${snapshot.items.length} releases`);
        const { table, body } = makeTable(["Rank", "Movement", "Release", ""]);
        for (const item of snapshot.items) {
          const row = document.createElement("tr");
          addText(row, "td", "", `#${item.rank}`);
          const movement = document.createElement("td");
          addMovement(movement, item, snapshot.hasPreviousSnapshot);
          row.append(movement);
          const releaseCell = document.createElement("td");
          releaseCell.className = "track-cell";
          addText(releaseCell, "span", "track-name", item.title);
          addText(releaseCell, "span", "track-artist", item.artist);
          row.append(releaseCell);
          const action = document.createElement("td");
          addOutboundLink(action, item);
          row.append(action);
          body.append(row);
        }
        card.append(table);
        target.append(card);
      }
    }

    function renderEmpty(target, title, message) {
      const empty = document.createElement("div");
      empty.className = "empty";
      addText(empty, "strong", "", title);
      addText(empty, "span", "", message);
      target.append(empty);
    }

    function renderResults() {
      results.replaceChildren();
      const toolbar = document.createElement("div");
      toolbar.className = "results-toolbar";
      addText(toolbar, "h2", "", `${chartLabels[selectedChart]} · ${formatSnapshotTime(selectedSnapshotTime)} KST`);
      const viewSwitch = document.createElement("div");
      viewSwitch.className = "view-switch";
      viewSwitch.setAttribute("role", "group");
      viewSwitch.setAttribute("aria-label", "Group chart results by");
      for (const [view, label] of [["release", "Release"], ["region", "Region"]]) {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "view-button";
        button.textContent = label;
        button.setAttribute("aria-pressed", String(activeView === view));
        button.addEventListener("click", () => {
          activeView = view;
          renderResults();
        });
        viewSwitch.append(button);
      }
      toolbar.append(viewSwitch);
      results.append(toolbar);
      const grid = document.createElement("div");
      grid.className = "results";
      results.append(grid);
      if (activeView === "release") renderReleaseView(grid);
      else renderRegionView(grid);
    }

    function formatSnapshotTime(value) {
      return new Intl.DateTimeFormat(undefined, {
        hour: "2-digit", minute: "2-digit", hourCycle: "h23", timeZone: "Asia/Seoul"
      }).format(new Date(value));
    }

    async function loadSnapshotTimes(hour) {
      requestController?.abort();
      requestController = new AbortController();
      const controller = requestController;
      selectedHour = hour;
      selectedMinute = null;
      selectedSnapshotTime = null;
      for (const button of hoursList.querySelectorAll("button")) {
        button.setAttribute("aria-pressed", String(Number(button.textContent.slice(0, 2)) === hour));
      }
      timesWrap.hidden = false;
      timesList.replaceChildren();
      results.replaceChildren();
      resultItems = [];
      resultSnapshots = [];
      status.className = "status";
      status.textContent = `Loading saved times for ${String(hour).padStart(2, "0")}:00 KST…`;
      try {
        const params = new URLSearchParams({ date: selectedDate, chart: selectedChart, hour: String(hour) });
        const response = await fetch(`/api/history/times?${params}`, { signal: controller.signal });
        const payload = await response.json();
        if (!response.ok) throw new Error(payload.detail || "Could not load the saved snapshot times.");
        if (controller !== requestController) return;
        for (const snapshotTime of payload.times) {
          const timeLabel = formatSnapshotTime(snapshotTime);
          const button = document.createElement("button");
          button.type = "button";
          button.className = "time-button";
          button.textContent = `${timeLabel} KST`;
          button.dataset.snapshotTime = snapshotTime;
          button.setAttribute("aria-pressed", "false");
          button.setAttribute("aria-label", `Saved chart snapshot at ${formatDay(selectedDate)} ${timeLabel} KST`);
          button.addEventListener("click", () => loadSelectedTime(snapshotTime));
          timesList.append(button);
        }
        status.textContent = payload.times.length
          ? `${payload.times.length} saved snapshot ${payload.times.length === 1 ? "time" : "times"} in ${String(hour).padStart(2, "0")}:00 KST.`
          : "No saved snapshots are available in this hour.";
      } catch (error) {
        if (error.name === "AbortError") return;
        status.className = "status error";
        status.textContent = error.message || "Could not load the saved snapshot times.";
      }
    }

    async function loadSelectedTime(snapshotTime) {
      requestController?.abort();
      requestController = new AbortController();
      const controller = requestController;
      selectedSnapshotTime = snapshotTime;
      selectedMinute = new Date(snapshotTime).getUTCMinutes();
      for (const button of timesList.querySelectorAll("button")) {
        button.setAttribute("aria-pressed", String(button.dataset.snapshotTime === snapshotTime));
      }
      status.className = "status";
      status.textContent = `Loading chart results from ${formatSnapshotTime(snapshotTime)} KST…`;
      results.replaceChildren();
      resultItems = [];
      resultSnapshots = [];
      try {
        const pageSize = 50;
        let offset = 0;
        let total = 0;
        do {
          const params = new URLSearchParams({ date: selectedDate, chart: selectedChart, hour: String(selectedHour), minute: String(selectedMinute), limit: String(pageSize), offset: String(offset) });
          const response = await fetch(`/api/history?${params}`, { signal: controller.signal });
          const payload = await response.json();
          if (!response.ok) throw new Error(payload.detail || "Could not load these saved charts.");
          if (controller !== requestController) return;
          total = payload.total;
          resultSnapshots.push(...payload.snapshots);
          for (const snapshot of payload.snapshots) {
            for (const item of snapshot.items) {
              resultItems.push({ ...item, region: snapshot.region, regionCode: snapshot.regionCode, hasPreviousSnapshot: snapshot.hasPreviousSnapshot });
            }
          }
          offset += payload.snapshots.length;
          if (payload.snapshots.length === 0) break;
        } while (offset < total);
        if (controller !== requestController) return;
        const selectedArtists = new Set(["felix", "olivia rodrigo", "illit"]);
        const selectedSongs = new Set(["unfair"]);
        const isSelectedRelease = (item) => {
          const artist = String(item.artist || "").trim().toLocaleLowerCase();
          const title = String(item.title || "").trim().toLocaleLowerCase();
          return selectedArtists.has(artist) || (selectedSongs.has(title) && artist === "felix");
        };
        resultItems = resultItems.filter(isSelectedRelease);
        resultSnapshots = resultSnapshots
          .map((snapshot) => ({ ...snapshot, items: snapshot.items.filter(isSelectedRelease) }))
          .filter((snapshot) => snapshot.items.length > 0);
        renderResults();
        results.scrollIntoView({ behavior: "smooth", block: "start" });
        status.textContent = `${resultItems.length.toLocaleString()} selected chart entries across ${resultSnapshots.length} storefronts from ${formatSnapshotTime(snapshotTime)} KST.`;
      } catch (error) {
        if (error.name === "AbortError") return;
        status.className = "status error";
        status.textContent = error.message || "Could not load saved chart results.";
      }
    }

    async function loadCalendar(year, month) {
      requestController?.abort();
      resetSelection();
      status.className = "status";
      status.textContent = "Loading saved chart days…";
      calendar.setAttribute("aria-busy", "true");
      const params = new URLSearchParams();
      if (year !== undefined && month !== undefined) {
        params.set("year", String(year));
        params.set("month", String(month));
      }
      try {
        const response = await fetch(`/api/history/calendar${params.size ? `?${params}` : ""}`);
        const payload = await response.json();
        if (!response.ok) throw new Error(payload.detail || "Could not load saved chart days.");
        visibleYear = payload.year;
        visibleMonth = payload.month;
        latestDate = payload.latestDate;
        daysWithData = payload.days;
        renderCalendar();
        const dateCount = Object.keys(daysWithData).length;
        status.textContent = dateCount ? `${dateCount} day${dateCount === 1 ? "" : "s"} with saved charts in this month.` : "No charts are saved in this month. Use the arrows to browse other months.";
      } catch (error) {
        status.className = "status error";
        status.textContent = error.message || "Could not load saved chart days.";
        monthTitle.textContent = "Calendar unavailable";
      } finally {
        calendar.removeAttribute("aria-busy");
      }
    }

    chartButtons.forEach((button) => button.addEventListener("click", () => chooseChart(button.dataset.chart)));
    previousMonthButton.addEventListener("click", () => {
      const previous = new Date(Date.UTC(visibleYear, visibleMonth - 2, 1));
      loadCalendar(previous.getUTCFullYear(), previous.getUTCMonth() + 1);
    });
    nextMonthButton.addEventListener("click", () => {
      const next = new Date(Date.UTC(visibleYear, visibleMonth, 1));
      loadCalendar(next.getUTCFullYear(), next.getUTCMonth() + 1);
    });
    loadCalendar();
  </script>
</body>
</html>"""
