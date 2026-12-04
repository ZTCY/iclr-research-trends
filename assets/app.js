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
  const allowed = new Set(["2025", "2026", "2027", "history"]);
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

function renderHistory(history) {
  const list = document.querySelector("#history-list");
  list.innerHTML = [...history].reverse().map((entry) => `
    <article class="history-card">
      <div>
        <div class="history-date">${escapeHtml(entry.sourceDate)}</div>
        <div class="history-meta">${escapeHtml(entry.phase)} · ${escapeHtml(entry.population)}</div>
      </div>
      <div>
        <div class="history-summary">
          <div><span>Public records</span><strong>${numberFormat.format(entry.publicRecords)}</strong></div>
          <div><span>Analysis population</span><strong>${numberFormat.format(entry.analysisCount)}</strong></div>
          <div><span>Leading theme</span><strong>${escapeHtml(entry.topGroups[0]?.label || "—")}</strong></div>
        </div>
      </div>
    </article>`).join("");
}

fetch("site/data/report.json")
  .then((response) => {
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    return response.json();
  })
  .then((report) => {
    render2027(report.years["2027"]);
    render2026(report.years["2026"]);
    render2025(report.years["2025"]);
    renderHistory(report.history);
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
