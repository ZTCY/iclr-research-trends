const numberFormat = new Intl.NumberFormat("en-US");
const pctFormat = new Intl.NumberFormat("en-US", {
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
});

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function tableRows(rows, valueKey, label, percentKey) {
  return `
    <thead><tr><th>${escapeHtml(label)}</th><th class="number">Count</th>${percentKey ? '<th class="number">Share</th>' : ""}</tr></thead>
    <tbody>
      ${rows.map((row) => `
        <tr>
          <td>${escapeHtml(row.label)}</td>
          <td class="number">${numberFormat.format(row[valueKey])}</td>
          ${percentKey ? `<td class="number">${pctFormat.format(row[percentKey])}%</td>` : ""}
        </tr>`).join("")}
    </tbody>`;
}

function metric(label, value) {
  return `<div class="metric"><span>${escapeHtml(label)}</span><strong>${value}</strong></div>`;
}

function showView(name) {
  const allowed = new Set(["2024", "2025", "2026", "2027", "history"]);
  const view = allowed.has(name) ? name : "2027";
  document.querySelectorAll("[data-view-panel]").forEach((panel) => {
    panel.hidden = panel.dataset.viewPanel !== view;
  });
  document.querySelectorAll(".tab").forEach((tab) => {
    const active = tab.dataset.view === view;
    tab.classList.toggle("active", active);
    tab.setAttribute("aria-selected", String(active));
  });
  document.title = view === "history"
    ? "History · ICLR Research Trends"
    : `ICLR ${view} · ICLR Research Trends`;
}

function render2027(year) {
  const phase = document.querySelector("#phase-2027");
  phase.innerHTML = `
    <span class="phase-label">${year.phase === "pre_decision" ? "PRE-DECISION" : "DECISION-AWARE"}</span>
    <strong>${escapeHtml(year.population)}</strong>
    <p>Source ${escapeHtml(year.sourceDate)}. ${escapeHtml(year.description)}</p>`;

  document.querySelector("#metrics-2027").innerHTML = [
    metric("Public records", numberFormat.format(year.publicRecords)),
    metric("Analysis population", numberFormat.format(year.paperCount)),
    metric("Primary areas", year.areas.length),
    metric("Themes tracked", year.groups.length),
  ].join("");

  document.querySelector("#chart-2027-keywords").src = year.charts.keywords;
  document.querySelector("#chart-2027-areas").src = year.charts.areas;
  document.querySelector("#chart-2027-groups").src = year.charts.groups;
  document.querySelector("#areas-2027").innerHTML = tableRows(year.areas.slice(0, 12), "count", "Area", "pct");
  document.querySelector("#keywords-2027").innerHTML = tableRows(year.keywords.slice(0, 20), "count", "Keyword", "pct");
  document.querySelector("#comparison-2027").innerHTML = `
    <thead><tr><th>Theme</th><th class="number">2027 / 100</th><th class="number">2026 / 100</th><th class="number">Δ</th></tr></thead>
    <tbody>${year.comparison.map((row) => `
      <tr>
        <td>${escapeHtml(row.label)}</td>
        <td class="number">${pctFormat.format(row.currentRate)}</td>
        <td class="number">${pctFormat.format(row.baselineRate)}</td>
        <td class="number ${row.delta >= 0 ? "delta-positive" : "delta-negative"}">${row.delta >= 0 ? "+" : ""}${pctFormat.format(row.delta)}</td>
      </tr>`).join("")}
    </tbody>`;
}

function render2026(year) {
  document.querySelector("#phase-2026").innerHTML = `
    <span class="phase-label">FROZEN BASELINE</span>
    <strong>5,356 accepted papers</strong>
    <p>Author keywords, primary areas, and oral-presentation enrichment.</p>`;
  document.querySelector("#metrics-2026").innerHTML = [
    metric("Accepted papers", numberFormat.format(year.paperCount)),
    metric("Primary areas", year.areas.length),
    metric("Themes tracked", year.groups.length),
    metric("Oral-enriched keywords", numberFormat.format(year.enrichment.length)),
  ].join("");

  document.querySelector("#chart-2026-hero").src = year.charts.hero;
  document.querySelector("#chart-2026-groups").src = year.charts.groups;
  document.querySelector("#chart-2026-enrichment").src = year.charts.enrichment;
  document.querySelector("#groups-2026").innerHTML = `
    <thead><tr><th>Theme</th><th class="number">Keyword hits</th></tr></thead>
    <tbody>${year.groups.slice(0, 16).map((row) => `
      <tr><td>${escapeHtml(row.label)}</td><td class="number">${numberFormat.format(row.hits)}</td></tr>`).join("")}
    </tbody>`;
  document.querySelector("#enrichment-2026").innerHTML = `
    <thead><tr><th>Keyword</th><th class="number">Total</th><th class="number">Enrichment</th></tr></thead>
    <tbody>${year.enrichment.slice(0, 15).map((row) => `
      <tr><td>${escapeHtml(row.label)}</td><td class="number">${numberFormat.format(row.total)}</td><td class="number">${row.enrichment.toFixed(2)}×</td></tr>`).join("")}
    </tbody>`;
}

function render2024(year) {
  document.querySelector("#phase-2024").innerHTML = `
    <span class="phase-label">FIXED BASELINE</span>
    <strong>2,260 accepted papers</strong>
    <p>${year.status.map((item) => `${numberFormat.format(item.count)} ${escapeHtml(item.label)}`).join(", ")}.</p>`;
  document.querySelector("#metrics-2024").innerHTML = [
    metric("Accepted papers", numberFormat.format(year.paperCount)),
    metric("Primary areas", year.areas.length),
    metric("Themes tracked", year.groups.length),
    metric("Presentation types", year.status.length),
  ].join("");

  document.querySelector("#chart-2024-hero").src = year.charts.hero;
  document.querySelector("#chart-2024-groups").src = year.charts.groups;
  document.querySelector("#chart-2024-enrichment").src = year.charts.enrichment;
  document.querySelector("#groups-2024").innerHTML = `
    <thead><tr><th>Theme</th><th class="number">Keyword hits</th></tr></thead>
    <tbody>${year.groups.slice(0, 16).map((row) => `
      <tr><td>${escapeHtml(row.label)}</td><td class="number">${numberFormat.format(row.hits)}</td></tr>`).join("")}
    </tbody>`;
  document.querySelector("#enrichment-2024").innerHTML = `
    <thead><tr><th>Keyword</th><th class="number">Total</th><th class="number">Enrichment</th></tr></thead>
    <tbody>${year.enrichment.slice(0, 15).map((row) => `
      <tr><td>${escapeHtml(row.label)}</td><td class="number">${numberFormat.format(row.total)}</td><td class="number">${row.enrichment.toFixed(2)}×</td></tr>`).join("")}
    </tbody>`;
  document.querySelector("#comparison-2024").innerHTML = `
    <thead><tr><th>Theme</th><th class="number">2024 / 100</th><th class="number">2025 / 100</th><th class="number">Δ</th></tr></thead>
    <tbody>${year.comparison.map((row) => `
      <tr>
        <td>${escapeHtml(row.label)}</td>
        <td class="number">${pctFormat.format(row.currentRate)}</td>
        <td class="number">${pctFormat.format(row.baselineRate)}</td>
        <td class="number ${row.delta >= 0 ? "delta-positive" : "delta-negative"}">${row.delta >= 0 ? "+" : ""}${pctFormat.format(row.delta)}</td>
      </tr>`).join("")}
    </tbody>`;
}

function render2025(year) {
  document.querySelector("#phase-2025").innerHTML = `
    <span class="phase-label">FIXED BASELINE</span>
    <strong>3,703 accepted papers</strong>
    <p>213 Oral, 380 Spotlight, and 3,110 Poster presentations.</p>`;
  document.querySelector("#metrics-2025").innerHTML = [
    metric("Accepted papers", numberFormat.format(year.paperCount)),
    metric("Primary areas", year.areas.length),
    metric("Themes tracked", year.groups.length),
    metric("Presentation types", year.status.length),
  ].join("");

  document.querySelector("#chart-2025-hero").src = year.charts.hero;
  document.querySelector("#chart-2025-groups").src = year.charts.groups;
  document.querySelector("#chart-2025-enrichment").src = year.charts.enrichment;
  document.querySelector("#groups-2025").innerHTML = `
    <thead><tr><th>Theme</th><th class="number">Keyword hits</th></tr></thead>
    <tbody>${year.groups.slice(0, 16).map((row) => `
      <tr><td>${escapeHtml(row.label)}</td><td class="number">${numberFormat.format(row.hits)}</td></tr>`).join("")}
    </tbody>`;
  document.querySelector("#enrichment-2025").innerHTML = `
    <thead><tr><th>Keyword</th><th class="number">Total</th><th class="number">Enrichment</th></tr></thead>
    <tbody>${year.enrichment.slice(0, 15).map((row) => `
      <tr><td>${escapeHtml(row.label)}</td><td class="number">${numberFormat.format(row.total)}</td><td class="number">${row.enrichment.toFixed(2)}×</td></tr>`).join("")}
    </tbody>`;
  document.querySelector("#comparison-2025").innerHTML = `
    <thead><tr><th>Theme</th><th class="number">2025 / 100</th><th class="number">2026 / 100</th><th class="number">Δ</th></tr></thead>
    <tbody>${year.comparison.map((row) => `
      <tr>
        <td>${escapeHtml(row.label)}</td>
        <td class="number">${pctFormat.format(row.currentRate)}</td>
        <td class="number">${pctFormat.format(row.baselineRate)}</td>
        <td class="number ${row.delta >= 0 ? "delta-positive" : "delta-negative"}">${row.delta >= 0 ? "+" : ""}${pctFormat.format(row.delta)}</td>
      </tr>`).join("")}
    </tbody>`;
}

function renderGlobalTrends(data) {
  document.querySelector("#trend-years").innerHTML = data.years
    .map((year) => metric(
      `${year.label} · ${year.population}`,
      numberFormat.format(year.paperCount),
    ))
    .join("");
  document.querySelector("#trend-caveat").textContent = data.caveat;

  const selected = [...data.risers.slice(0, 4), ...data.fallers.slice(0, 4)]
    .filter((item, index, items) => items.findIndex((candidate) => candidate.id === item.id) === index);
  const colors = ["#1f6868", "#456f9b", "#c96d45", "#7a8f4b", "#8b6c9c", "#b08a35", "#5d7c89", "#a64d5c"];
  const width = 1100;
  const height = 430;
  const margin = { top: 20, right: 30, bottom: 52, left: 64 };
  const plotWidth = width - margin.left - margin.right;
  const plotHeight = height - margin.top - margin.bottom;
  const xPositions = data.years.map((_, index) => (
    margin.left + (plotWidth * index) / Math.max(data.years.length - 1, 1)
  ));
  const maxRate = Math.max(2, ...selected.flatMap((item) => Object.values(item.rates)));
  const yMax = Math.ceil(maxRate / 2) * 2;
  const y = (value) => margin.top + plotHeight - (value / yMax) * plotHeight;
  const tickValues = [0, yMax / 4, yMax / 2, (3 * yMax) / 4, yMax];

  const grid = tickValues.map((tick) => `
    <line x1="${margin.left}" y1="${y(tick)}" x2="${width - margin.right}" y2="${y(tick)}" stroke="#d9d8cf" stroke-width="1" />
    <text x="${margin.left - 12}" y="${y(tick) + 4}" text-anchor="end" fill="#67737a" font-size="11">${pctFormat.format(tick)}</text>
  `).join("");
  const yearLabels = data.years.map((year, index) => `
    <text x="${xPositions[index]}" y="${height - 20}" text-anchor="middle" fill="#667085" font-size="12" font-weight="600">${year.year}</text>
  `).join("");
  const lines = selected.map((item, index) => {
    const color = colors[index % colors.length];
    const values = data.years.map((year) => item.rates[year.year]);
    const points = values.map((value, yearIndex) => [xPositions[yearIndex], y(value)]);
    return `
      <polyline points="${points.map((point) => point.join(",")).join(" ")}" fill="none" stroke="${color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" />
      ${points.map((point) => `<circle cx="${point[0]}" cy="${point[1]}" r="5" fill="${color}" stroke="#fffdf7" stroke-width="2" />`).join("")}
    `;
  }).join("");
  document.querySelector("#trend-chart").innerHTML = `
    <svg width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="img" aria-label="Theme trajectories from ICLR 2024 through ICLR 2027">
      ${grid}${yearLabels}${lines}
    </svg>`;
  document.querySelector("#trend-legend").innerHTML = selected.map((item, index) => `
    <span class="legend-item"><span class="legend-swatch" style="background:${colors[index % colors.length]}"></span>${escapeHtml(item.label)}</span>
  `).join("");

  const firstYear = data.years[0].year;
  const lastYear = data.years[data.years.length - 1].year;
  const renderMovers = (items, rising) => items.map((item) => `
    <div class="mover">
      <div><strong>${escapeHtml(item.label)}</strong><br><span>${firstYear} ${pctFormat.format(item.rates[firstYear])} → ${lastYear} ${pctFormat.format(item.rates[lastYear])} per 100</span></div>
      <strong class="${rising ? "delta-positive" : "delta-negative"}">${item.delta >= 0 ? "+" : ""}${pctFormat.format(item.delta)}</strong>
    </div>`).join("");
  document.querySelector("#trend-risers").innerHTML = renderMovers(data.risers, true);
  document.querySelector("#trend-fallers").innerHTML = renderMovers(data.fallers, false);
  document.querySelector("#global-trend-table").innerHTML = `
    <thead><tr><th>Theme</th>${data.years.map((year) => `<th class="number">${year.year}</th>`).join("")}<th class="number">Δ ${String(firstYear).slice(-2)}→${String(lastYear).slice(-2)}</th></tr></thead>
    <tbody>${data.series.map((item) => `
      <tr>
        <td>${escapeHtml(item.label)}</td>
        ${data.years.map((year) => `<td class="number">${pctFormat.format(item.rates[year.year])}</td>`).join("")}
        <td class="number ${item.delta >= 0 ? "delta-positive" : "delta-negative"}">${item.delta >= 0 ? "+" : ""}${pctFormat.format(item.delta)}</td>
      </tr>`).join("")}
    </tbody>`;
}

fetch(`site/data/report.json?v=${Date.now()}`)
  .then((response) => {
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    return response.json();
  })
  .then((report) => {
    render2027(report.years["2027"]);
    render2026(report.years["2026"]);
    render2025(report.years["2025"]);
    render2024(report.years["2024"]);
    renderGlobalTrends(report.globalTrends);
  })
  .catch((error) => {
    document.querySelector("main").innerHTML = `
      <div class="table-card"><h2>Could not load trend data</h2><p>${escapeHtml(error.message)}</p></div>`;
  });

document.querySelectorAll(".tab").forEach((tab) => {
  tab.addEventListener("click", () => {
    location.hash = tab.dataset.view;
  });
});
window.addEventListener("hashchange", () => showView(location.hash.slice(1)));
showView(location.hash.slice(1));
