(() => {
  const els = {
    filterForm: document.getElementById("filterForm"),
    startDate: document.getElementById("startDate"),
    endDate: document.getElementById("endDate"),
    districtSelect: document.getElementById("districtSelect"),
    resetBtn: document.getElementById("resetBtn"),
    refreshBtn: document.getElementById("refreshBtn"),
    refreshInterval: document.getElementById("refreshInterval"),
    lastUpdated: document.getElementById("lastUpdated"),
    simulatedBanner: document.getElementById("simulatedBanner"),
    simulatedText: document.getElementById("simulatedText"),
    errorBanner: document.getElementById("errorBanner"),
    kpiTotalCalls: document.getElementById("kpiTotalCalls"),
    kpiTotalSub: document.getElementById("kpiTotalSub"),
    kpiAnswerRate: document.getElementById("kpiAnswerRate"),
    kpiAnswerSub: document.getElementById("kpiAnswerSub"),
    kpiAvgWait: document.getElementById("kpiAvgWait"),
    kpiWaitSub: document.getElementById("kpiWaitSub"),
    kpiAht: document.getElementById("kpiAht"),
    kpiResolutionRate: document.getElementById("kpiResolutionRate"),
    kpiResolutionSub: document.getElementById("kpiResolutionSub"),
    forecastSplitMeta: document.getElementById("forecastSplitMeta"),
    forecastDisclaimer: document.getElementById("forecastDisclaimer"),
    forecastError: document.getElementById("forecastError"),
    forecastModelErr: document.getElementById("forecastModelErr"),
    forecastBaseErr: document.getElementById("forecastBaseErr"),
    forecastNextDay: document.getElementById("forecastNextDay"),
  };

  let dailyChart = null;
  let districtChart = null;
  let issueChart = null;
  let forecastChart = null;
  let refreshTimerId = null;
  let defaultBounds = { minDate: "", maxDate: "" };

  function showError(message) {
    if (!message) {
      els.errorBanner.classList.add("hidden");
      els.errorBanner.textContent = "";
      return;
    }
    els.errorBanner.textContent = message;
    els.errorBanner.classList.remove("hidden");
  }

  function handleAuthStatus(res) {
    if (res.status === 401 || res.status === 403) {
      window.location.href = "/login/";
      return true;
    }
    return false;
  }

  function formatDuration(seconds) {
    const s = Math.round(Number(seconds) || 0);
    if (s < 60) return `${s}s`;
    const mins = Math.floor(s / 60);
    const rem = s % 60;
    return rem === 0 ? `${mins}m` : `${mins}m ${rem}s`;
  }

  function buildQueryParams() {
    const params = new URLSearchParams();
    if (els.startDate.value) params.set("start_date", els.startDate.value);
    if (els.endDate.value) params.set("end_date", els.endDate.value);
    if (els.districtSelect.value && els.districtSelect.value !== "all") {
      params.set("district", els.districtSelect.value);
    }
    return params.toString();
  }

  function renderKpis(kpis) {
    els.kpiTotalCalls.textContent = kpis.total_calls.toLocaleString();
    els.kpiTotalSub.textContent = `${kpis.answered_calls.toLocaleString()} answered · ${kpis.abandoned_calls.toLocaleString()} abandoned`;

    els.kpiAnswerRate.textContent = `${kpis.answer_rate_pct.toFixed(1)}%`;
    els.kpiAnswerSub.textContent = `${kpis.abandonment_rate_pct.toFixed(1)}% abandoned`;

    els.kpiAvgWait.textContent = formatDuration(kpis.avg_wait_seconds);
    els.kpiWaitSub.textContent = `Answered ${formatDuration(kpis.answered_avg_wait_seconds)} · Abandoned ${formatDuration(kpis.abandoned_avg_wait_seconds)}`;

    els.kpiAht.textContent = formatDuration(kpis.avg_handling_time_seconds);

    els.kpiResolutionRate.textContent = `${kpis.resolution_rate_pct.toFixed(1)}%`;
    els.kpiResolutionSub.textContent = `${kpis.resolved_calls.toLocaleString()} of ${kpis.answered_calls.toLocaleString()} answered`;
  }

  function renderMeta(meta) {
    if (meta.includes_simulated) {
      els.simulatedText.textContent = `${meta.simulated_count.toLocaleString()} simulated records are included in this view. Metrics and forecasts validate pipeline behavior and do not reflect real Andhra Pradesh statistics.`;
      els.simulatedBanner.classList.remove("hidden");
    } else {
      els.simulatedBanner.classList.add("hidden");
    }

    const updated = new Date(meta.last_updated);
    els.lastUpdated.textContent = `Updated ${isNaN(updated) ? meta.last_updated : updated.toLocaleTimeString()}`;
  }

  function renderDailyTrend(rows) {
    const ctx = document.getElementById("dailyTrendChart");
    const labels = rows.map((r) => r.date);
    const answered = rows.map((r) => r.answered_calls);
    const abandoned = rows.map((r) => r.abandoned_calls);

    if (dailyChart) dailyChart.destroy();
    dailyChart = new Chart(ctx, {
      type: "line",
      data: {
        labels,
        datasets: [
          {
            label: "Answered",
            data: answered,
            borderColor: "#1d4ed8",
            backgroundColor: "rgba(29, 78, 216, 0.12)",
            tension: 0.25,
            fill: true,
          },
          {
            label: "Abandoned",
            data: abandoned,
            borderColor: "#dc2626",
            backgroundColor: "rgba(220, 38, 38, 0.08)",
            tension: 0.25,
            fill: true,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: { mode: "index", intersect: false },
        scales: { y: { beginAtZero: true, ticks: { precision: 0 } } },
      },
    });
  }

  function renderDistrictComparison(rows) {
    const ctx = document.getElementById("districtChart");
    const topRows = rows.slice(0, 15);
    const labels = topRows.map((r) => r.district_name);
    const answered = topRows.map((r) => r.answered_calls);
    const abandoned = topRows.map((r) => r.abandoned_calls);

    if (districtChart) districtChart.destroy();
    districtChart = new Chart(ctx, {
      type: "bar",
      data: {
        labels,
        datasets: [
          { label: "Answered", data: answered, backgroundColor: "#2563eb" },
          { label: "Abandoned", data: abandoned, backgroundColor: "#ef4444" },
        ],
      },
      options: {
        indexAxis: "y",
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          x: { stacked: true, beginAtZero: true, ticks: { precision: 0 } },
          y: { stacked: true },
        },
      },
    });
  }

  function renderIssueBreakdown(rows) {
    const ctx = document.getElementById("issueChart");
    const palette = [
      "#1d4ed8",
      "#0ea5e9",
      "#10b981",
      "#f59e0b",
      "#ef4444",
      "#8b5cf6",
      "#64748b",
    ];

    if (issueChart) issueChart.destroy();
    issueChart = new Chart(ctx, {
      type: "doughnut",
      data: {
        labels: rows.map((r) => r.issue_type),
        datasets: [
          {
            data: rows.map((r) => r.total_calls),
            backgroundColor: rows.map((_, i) => palette[i % palette.length]),
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { position: "bottom" },
          tooltip: {
            callbacks: {
              label: (context) => {
                const item = rows[context.dataIndex];
                return `${item.issue_type}: ${item.total_calls} (${item.share_pct}% · ${item.resolution_rate_pct}% resolved)`;
              },
            },
          },
        },
      },
    });
  }

  function renderForecast(data) {
    els.forecastError.classList.add("hidden");
    const { split, metrics, test_series: series, next_day_forecast: nextDay, meta } = data;
    els.forecastSplitMeta.textContent =
      `Train: ${split.train_start} → ${split.train_end} (${split.train_rows} rows) · Test: ${split.test_start} → ${split.test_end} (${split.test_rows} rows)`;
    els.forecastDisclaimer.textContent = meta?.disclaimer || "";
    els.forecastModelErr.textContent = `${metrics.model_mae} / ${metrics.model_rmse}`;
    els.forecastBaseErr.textContent = `${metrics.baseline_mae} / ${metrics.baseline_rmse}`;
    els.forecastNextDay.textContent =
      `${nextDay.target_date}: ${nextDay.total_predicted_calls} calls (last wk ${nextDay.total_last_week_calls})`;

    const ctx = document.getElementById("forecastChart");
    if (forecastChart) forecastChart.destroy();
    forecastChart = new Chart(ctx, {
      type: "line",
      data: {
        labels: series.map((r) => r.date),
        datasets: [
          {
            label: "Actual Calls",
            data: series.map((r) => r.actual_calls),
            borderColor: "#0f172a",
            backgroundColor: "rgba(15, 23, 42, 0.08)",
            borderWidth: 2,
            tension: 0.2,
          },
          {
            label: "Model Predicted",
            data: series.map((r) => r.predicted_calls),
            borderColor: "#1d4ed8",
            borderDash: [5, 4],
            borderWidth: 2,
            tension: 0.2,
          },
          {
            label: "Last-Week Baseline",
            data: series.map((r) => r.baseline_calls),
            borderColor: "#f59e0b",
            borderDash: [2, 3],
            borderWidth: 2,
            tension: 0.2,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: { mode: "index", intersect: false },
        scales: { y: { beginAtZero: true, ticks: { precision: 0 } } },
      },
    });
  }

  async function fetchForecast() {
    const params = new URLSearchParams();
    if (els.districtSelect.value && els.districtSelect.value !== "all") {
      params.set("district", els.districtSelect.value);
    }
    const url = params.toString() ? `/api/forecast/?${params.toString()}` : "/api/forecast/";
    try {
      const res = await fetch(url);
      if (handleAuthStatus(res)) return;
      const data = await res.json();
      if (!res.ok) {
        els.forecastError.textContent = data.detail || "Forecast unavailable for this selection.";
        els.forecastError.classList.remove("hidden");
        return;
      }
      renderForecast(data);
    } catch (err) {
      els.forecastError.textContent = `Could not load forecast: ${err.message}`;
      els.forecastError.classList.remove("hidden");
    }
  }

  async function fetchDashboard() {
    showError("");
    const query = buildQueryParams();
    const url = query ? `/api/dashboard/?${query}` : "/api/dashboard/";
    try {
      const res = await fetch(url);
      if (handleAuthStatus(res)) return;
      const data = await res.json();
      if (!res.ok) {
        const msg = typeof data === "object" ? Object.values(data).flat().join(" ") : "Request failed.";
        showError(msg || `HTTP ${res.status}`);
        return;
      }
      renderKpis(data.kpis);
      renderMeta(data.meta);
      renderDailyTrend(data.daily_trend);
      renderDistrictComparison(data.district_comparison);
      renderIssueBreakdown(data.issue_breakdown);
    } catch (err) {
      showError(`Could not load dashboard data: ${err.message}`);
    }
    await fetchForecast();
  }

  async function initDistricts() {
    try {
      const res = await fetch("/api/districts/");
      if (handleAuthStatus(res)) return;
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      for (const d of data.districts) {
        const opt = document.createElement("option");
        opt.value = d.code;
        opt.textContent = `${d.name} (${d.code})`;
        els.districtSelect.appendChild(opt);
      }
      if (data.meta?.min_date && data.meta?.max_date) {
        defaultBounds = { minDate: data.meta.min_date, maxDate: data.meta.max_date };
        els.startDate.value = defaultBounds.minDate;
        els.endDate.value = defaultBounds.maxDate;
      }
    } catch (err) {
      showError(`Could not load district options: ${err.message}`);
    }
  }

  function resetRefreshTimer() {
    if (refreshTimerId) {
      clearInterval(refreshTimerId);
      refreshTimerId = null;
    }
    const ms = Number(els.refreshInterval.value);
    if (ms > 0) {
      refreshTimerId = setInterval(fetchDashboard, ms);
    }
  }

  els.filterForm.addEventListener("submit", (e) => {
    e.preventDefault();
    fetchDashboard();
  });

  els.resetBtn.addEventListener("click", () => {
    els.startDate.value = defaultBounds.minDate;
    els.endDate.value = defaultBounds.maxDate;
    els.districtSelect.value = "all";
    fetchDashboard();
  });

  els.refreshBtn.addEventListener("click", fetchDashboard);
  els.refreshInterval.addEventListener("change", resetRefreshTimer);

  document.addEventListener("DOMContentLoaded", async () => {
    await initDistricts();
    await fetchDashboard();
    resetRefreshTimer();
  });
})();
