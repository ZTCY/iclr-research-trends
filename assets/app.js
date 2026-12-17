const numberFormat = new Intl.NumberFormat("en-US");
const chartVersion = new URL(document.currentScript.src).searchParams.get("v");
const pctFormat = new Intl.NumberFormat("en-US", {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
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
    <thead><tr><th>${escapeHtml(label)}</th><th class="number">Papers</th>${percentKey ? '<th class="number">Sample share</th>' : ""}</tr></thead>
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

function setChart(selector, path) {
  const url = new URL(path, document.baseURI);
  if (chartVersion) url.searchParams.set("v", chartVersion);
  document.querySelector(selector).src = url.href;
}

function sourceDetails(year) {
  const isMirror = year.year !== 2026;
  const url = isMirror ? `${year.sourceUrl}/tree/${year.sourceRevision}` : year.sourceUrl;
  return `<a href="${escapeHtml(url)}">Source revision ${escapeHtml(year.sourceRevision.slice(0, 8))}</a> · ${isMirror ? "Mirror revision date" : "Commit date"} ${escapeHtml(year.sourceDate)}`;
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
    if (active) tab.setAttribute("aria-current", "page");
    else tab.removeAttribute("aria-current");
  });
  document.title = view === "history"
    ? "History · ICLR Research Trends"
    : `ICLR ${view} · ICLR Research Trends`;
}

function render2027(year) {
  const phase = document.querySelector("#phase-2027");
  phase.innerHTML = `
    <span class="phase-label">ANALYSIS POPULATION</span>
    <strong>${escapeHtml(year.population)}</strong>
    <p>${sourceDetails(year)}. ${escapeHtml(year.description)}</p>`;

  document.querySelector("#metrics-2027").innerHTML = [
    metric("Public records", numberFormat.format(year.publicRecords)),
    metric("Analysis population", numberFormat.format(year.paperCount)),
    metric("Primary areas", year.areas.length),
    metric("Themes tracked", year.groups.length),
  ].join("");

  setChart("#chart-2027-keywords", year.charts.keywords);
  setChart("#chart-2027-areas", year.charts.areas);
  setChart("#chart-2027-groups", year.charts.groups);
  setChart("#chart-2027-status", year.charts.status);
  document.querySelector("#areas-2027").innerHTML = tableRows(year.areas.slice(0, 12), "count", "Area", "pct");
  document.querySelector("#keywords-2027").innerHTML = tableRows(year.keywords.slice(0, 25), "count", "Keyword", "pct");
  document.querySelector("#comparison-title-2027").textContent = `2027 ${year.population} vs. 2026 accepted papers`;
  document.querySelector("#comparison-note-2027").textContent = year.phase === "pre_decision"
    ? "Different populations. Keyword hits per 100 papers in each population."
    : "Keyword hits per 100 accepted papers in each source.";
  document.querySelector("#comparison-2027").innerHTML = `
    <thead><tr><th>Theme</th><th class="number">2027</th><th class="number">2026</th><th class="number">2027 − 2026</th></tr></thead>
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
    <span class="phase-label">ANALYSIS POPULATION</span>
    <strong>${numberFormat.format(year.paperCount)} accepted papers in source</strong>
    <p>${sourceDetails(year)}.</p>`;
  document.querySelector("#metrics-2026").innerHTML = [
    metric("Papers in dataset", numberFormat.format(year.paperCount)),
    metric("Primary areas", year.areas.length),
    metric("Themes tracked", year.groups.length),
    metric("Presentation types", year.status.length),
  ].join("");

  setChart("#chart-2026-hero", year.charts.hero);
  setChart("#chart-2026-groups", year.charts.groups);
  setChart("#chart-2026-enrichment", year.charts.enrichment);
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
    <span class="phase-label">ANALYSIS POPULATION</span>
    <strong>${numberFormat.format(year.paperCount)} accepted papers in source</strong>
    <p>${year.status.map((item) => `${numberFormat.format(item.count)} ${escapeHtml(item.label)}`).join(", ")}. ${sourceDetails(year)}.</p>`;
  document.querySelector("#metrics-2024").innerHTML = [
    metric("Accepted papers", numberFormat.format(year.paperCount)),
    metric("Primary areas", year.areas.length),
    metric("Themes tracked", year.groups.length),
    metric("Presentation types", year.status.length),
  ].join("");

  setChart("#chart-2024-hero", year.charts.hero);
  setChart("#chart-2024-groups", year.charts.groups);
  setChart("#chart-2024-enrichment", year.charts.enrichment);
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
    <thead><tr><th>Theme</th><th class="number">2024</th><th class="number">2025</th><th class="number">2025 − 2024</th></tr></thead>
    <tbody>${year.comparison.map((row) => `
      <tr>
        <td>${escapeHtml(row.label)}</td>
        <td class="number">${pctFormat.format(row.currentRate)}</td>
        <td class="number">${pctFormat.format(row.baselineRate)}</td>
        <td class="number ${row.delta <= 0 ? "delta-positive" : "delta-negative"}">${row.delta <= 0 ? "+" : ""}${pctFormat.format(-row.delta || 0)}</td>
      </tr>`).join("")}
    </tbody>`;
}

function render2025(year) {
  document.querySelector("#phase-2025").innerHTML = `
    <span class="phase-label">ANALYSIS POPULATION</span>
    <strong>${numberFormat.format(year.paperCount)} accepted papers in source</strong>
    <p>${year.status.map((item) => `${numberFormat.format(item.count)} ${escapeHtml(item.label)}`).join(", ")}. ${sourceDetails(year)}.</p>`;
  document.querySelector("#metrics-2025").innerHTML = [
    metric("Accepted papers", numberFormat.format(year.paperCount)),
    metric("Primary areas", year.areas.length),
    metric("Themes tracked", year.groups.length),
    metric("Presentation types", year.status.length),
  ].join("");

  setChart("#chart-2025-hero", year.charts.hero);
  setChart("#chart-2025-groups", year.charts.groups);
  setChart("#chart-2025-enrichment", year.charts.enrichment);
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
    <thead><tr><th>Theme</th><th class="number">2025</th><th class="number">2026</th><th class="number">2026 − 2025</th></tr></thead>
    <tbody>${year.comparison.map((row) => `
      <tr>
        <td>${escapeHtml(row.label)}</td>
        <td class="number">${pctFormat.format(row.currentRate)}</td>
        <td class="number">${pctFormat.format(row.baselineRate)}</td>
        <td class="number ${row.delta <= 0 ? "delta-positive" : "delta-negative"}">${row.delta <= 0 ? "+" : ""}${pctFormat.format(-row.delta || 0)}</td>
      </tr>`).join("")}
    </tbody>`;
}

function segmentDistanceSquared(point, [startX, startY], [endX, endY]) {
  const dx = endX - startX;
  const dy = endY - startY;
  const position = ((point.x - startX) * dx + (point.y - startY) * dy) / (dx ** 2 + dy ** 2);
  const fraction = Math.max(0, Math.min(1, position));
  return (point.x - (startX + fraction * dx)) ** 2 + (point.y - (startY + fraction * dy)) ** 2;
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
  const colors = ["#0072b2", "#b04400", "#007b5b", "#984678", "#63441d", "#386678", "#6a4a8a", "#334155"];
  const colorFor = (item) => colors[item.styleIndex % colors.length];
  const width = 760;
  const height = 380;
  const margin = { top: 36, right: 32, bottom: 42, left: 44 };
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
    <line class="trend-grid" x1="${margin.left}" y1="${y(tick)}" x2="${width - margin.right}" y2="${y(tick)}" stroke-width="1" />
    <text x="${margin.left - 8}" y="${y(tick) + 4}" text-anchor="end" font-size="13">${numberFormat.format(tick)}</text>
  `).join("");
  const yearLabels = data.years.map((year, index) => `
    <text x="${xPositions[index]}" y="${height - 14}" text-anchor="middle" font-size="14" font-weight="600">${year.year}</text>
  `).join("");
  const trajectories = selected.map((item) =>
    data.years.map((year, index) => [xPositions[index], y(item.rates[year.year])])
  );
  const lines = selected.map((item, index) => {
    const color = colorFor(item);
    const marker = item.styleIndex < colors.length ? "circle" : "rect";
    const values = data.years.map((year) => item.rates[year.year]);
    const points = trajectories[index];
    return `<g class="trend-series" id="trend-line-${index}" role="button" tabindex="0" aria-label="${escapeHtml(item.label)}" aria-pressed="false">
      <polyline points="${points.slice(0, -1).map((point) => point.join(",")).join(" ")}" fill="none" stroke="${color}" stroke-width="3" stroke-linecap="round" />
      <polyline points="${points.slice(-2).map((point) => point.join(",")).join(" ")}" fill="none" stroke="${color}" stroke-width="3" stroke-dasharray="5 5" />
      ${points.map(([x, y], yearIndex) => {
        const position = marker === "circle" ? `cx="${x}" cy="${y}" r="5"` : `x="${x - 4}" y="${y - 4}" width="8" height="8"`;
        return `<${marker} data-point ${position} fill="${color}" stroke="var(--surface)" stroke-width="1.5"><title>${escapeHtml(item.label)} · ${data.years[yearIndex].year} · ${pctFormat.format(values[yearIndex])} hits per 100 papers</title></${marker}>`;
      }).join("")}
    </g>`;
  }).join("");
  document.querySelector("#trend-chart").innerHTML = `
    <svg width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="group" aria-label="Theme trajectories from ICLR 2024 through ICLR 2027. Exact values follow in the table.">
      <text x="${margin.left}" y="17" font-size="14">Keyword hits per 100 papers</text>
      ${grid}${yearLabels}${lines}
    </svg>`;
  const chart = document.querySelector("#trend-chart svg");
  const series = [...chart.querySelectorAll(".trend-series")];
  const selection = document.querySelector("#trend-selection");
  const selectionPrompt = selection.textContent;
  let activeIndex = -1;
  function selectTrajectory(index) {
    activeIndex = index === activeIndex ? -1 : index;
    chart.classList.toggle("has-selection", activeIndex !== -1);
    series.forEach((line, lineIndex) => line.setAttribute("aria-pressed", String(lineIndex === activeIndex)));
    selection.textContent = activeIndex === -1 ? selectionPrompt : selected[activeIndex].label;
  }
  chart.addEventListener("click", (event) => {
    if (event.detail === 0) {
      selectTrajectory(series.indexOf(event.target.closest(".trend-series")));
      return;
    }
    const transform = chart.getScreenCTM();
    const point = new DOMPoint(event.clientX, event.clientY).matrixTransform(transform.inverse());
    let bestDistance = (14 / transform.a) ** 2;
    let nearestIndex = -1;
    trajectories.forEach((points, index) => {
      if (series[index].getAttribute("aria-hidden") === "true") return;
      for (let segment = 1; segment < points.length; segment += 1) {
        const distance = segmentDistanceSquared(point, points[segment - 1], points[segment]);
        if (distance < bestDistance) {
          bestDistance = distance;
          nearestIndex = index;
        }
      }
    });
    selectTrajectory(nearestIndex);
  });
  document.querySelector(".trend-panel").addEventListener("keydown", (event) => {
    if (event.key === "Escape") selectTrajectory(-1);
    if (event.key !== "Enter" && event.key !== " ") return;
    const index = series.indexOf(event.target);
    if (index === -1) return;
    event.preventDefault();
    selectTrajectory(index);
  });
  document.querySelector("#trend-legend").innerHTML = selected.map((item, index) => `
    <button class="legend-item" type="button" aria-pressed="true" aria-controls="trend-line-${index}"><span class="legend-key" style="color:${colorFor(item)}" aria-hidden="true">${item.styleIndex < colors.length ? "●" : "■"}</span>${escapeHtml(item.label)}</button>
  `).join("");
  document.querySelectorAll("#trend-legend button").forEach((button, index) => {
    button.addEventListener("click", () => {
      const visible = button.getAttribute("aria-pressed") !== "true";
      button.setAttribute("aria-pressed", String(visible));
      series[index].setAttribute("aria-hidden", String(!visible));
      if (!visible && index === activeIndex) selectTrajectory(-1);
    });
  });

  const [firstYear, lastYear] = data.changeYears;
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

const loadStatus = document.querySelector("#load-status");
fetch("site/data/report.json", { cache: "no-cache" })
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
    document.querySelectorAll(".chart-card img").forEach((chart) => {
      const link = document.createElement("a");
      const viewport = document.createElement("div");
      link.href = chart.src;
      link.setAttribute("aria-label", `Open full-size chart: ${chart.alt}`);
      viewport.className = "chart-image";
      viewport.tabIndex = 0;
      viewport.setAttribute("role", "region");
      viewport.setAttribute("aria-label", `Scrollable image: ${chart.alt}`);
      chart.before(viewport);
      viewport.append(link);
      link.append(chart);
    });
    document.querySelectorAll(".table-scroll").forEach((region) => {
      region.tabIndex = 0;
      region.setAttribute("role", "region");
      region.setAttribute("aria-label", region.parentElement.querySelector("h2, h3").textContent);
    });
    loadStatus.hidden = true;
  })
  .catch((error) => {
    loadStatus.textContent = `Could not load trend data (${error.message}). Reload the page to retry.`;
  });

window.addEventListener("hashchange", () => {
  if (location.hash !== "#methodology") showView(location.hash.slice(1));
});
showView(location.hash.slice(1));
