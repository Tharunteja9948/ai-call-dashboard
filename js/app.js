// ===================================================================
// app.js — Main application logic, initialization, and event handlers
// ===================================================================

// ===== GENERATE ALL DATA =====
const districtData = generateDistrictData();
const agentData = generateAgentData();
const callLog = generateCallLog(60);

// ===== STATE =====
let currentDistrict = null; // null = "All Districts"

// ===== GET CURRENT DATA =====
function getCurrentData() {
  return currentDistrict ? districtData[currentDistrict] : getAggregateData(districtData);
}

// ===== RENDER DISTRICT PILLS =====
function renderDistrictPills() {
  const grid = document.getElementById('districtGrid');
  grid.innerHTML = '';

  // "All Districts" pill
  const allPill = document.createElement('button');
  allPill.className = 'district-pill' + (currentDistrict === null ? ' active' : '');
  allPill.innerHTML = '🌐 All Districts';
  allPill.onclick = () => selectDistrict(null);
  grid.appendChild(allPill);

  // Individual district pills
  DISTRICTS.forEach(d => {
    const pill = document.createElement('button');
    pill.className = 'district-pill' + (currentDistrict === d.name ? ' active' : '');
    pill.dataset.name = d.name;
    const calls = districtData[d.name].totalCalls;
    pill.innerHTML = `${d.name} <span style="color:var(--text-muted);font-size:11px;">${(calls / 1000).toFixed(1)}k</span>`;
    pill.onclick = () => selectDistrict(d.name);
    grid.appendChild(pill);
  });
}

// ===== FILTER DISTRICTS =====
function filterDistricts(query) {
  const pills = document.querySelectorAll('.district-pill');
  const q = query.toLowerCase();
  pills.forEach(pill => {
    const name = (pill.dataset.name || 'all').toLowerCase();
    pill.style.display = (name.includes(q) || q === '') ? '' : 'none';
  });
}

// ===== SELECT DISTRICT =====
function selectDistrict(name) {
  currentDistrict = name;
  renderDistrictPills();
  updateDashboard();
}

// ===== RENDER KPI CARDS =====
function renderKPIs(data) {
  const kpis = [
    {
      label: "Total Calls",
      value: data.totalCalls.toLocaleString(),
      color: "var(--accent-blue)",
      icon: "📞",
      sub: currentDistrict ? districtData[currentDistrict].zone : "All Zones"
    },
    {
      label: "Resolution Rate",
      value: data.resolutionRate + "%",
      color: "var(--accent-green)",
      icon: "✅",
      sub: data.resolutionRate >= 80 ? "Above Target" : "Below Target"
    },
    {
      label: "Avg Handle Time",
      value: data.handleTime + " min",
      color: "var(--accent-cyan)",
      icon: "⏱️",
      sub: "Per Call"
    },
    {
      label: "Customer Satisfaction",
      value: data.csat + " / 5",
      color: "var(--accent-amber)",
      icon: "⭐",
      sub: data.csat >= 4.0 ? "Excellent" : data.csat >= 3.5 ? "Good" : "Needs Improvement"
    },
    {
      label: "First Call Resolution",
      value: data.firstCallResolution + "%",
      color: "var(--accent-purple)",
      icon: "🎯",
      sub: "Resolved on First Contact"
    },
    {
      label: "Escalation Rate",
      value: data.escalationRate + "%",
      color: data.escalationRate > 10 ? "var(--accent-red)" : "var(--accent-green)",
      icon: "⚠️",
      sub: data.escalationRate > 10 ? "High — needs attention" : "Within threshold"
    }
  ];

  const grid = document.getElementById('kpiGrid');
  grid.innerHTML = kpis.map((k, i) => `
    <div class="card animate-in" style="animation-delay:${i * 60}ms">
      <div style="display:flex;justify-content:space-between;align-items:start;margin-bottom:12px;">
        <span style="font-size:11px;color:var(--text-muted);text-transform:uppercase;letter-spacing:0.5px;font-weight:600;">${k.label}</span>
        <span style="font-size:18px;">${k.icon}</span>
      </div>
      <div class="kpi-number" style="font-size:28px;font-weight:700;color:${k.color};margin-bottom:6px;">${k.value}</div>
      <div style="font-size:11px;color:var(--text-muted);">${k.sub}</div>
    </div>
  `).join('');
}

// ===== TAB SWITCHER =====
function switchTab(tabName, btn) {
  ['agents', 'calllog', 'aimodels', 'ranking'].forEach(t => {
    const el = document.getElementById('tab-' + t);
    if (el) el.style.display = 'none';
  });
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  const target = document.getElementById('tab-' + tabName);
  if (target) target.style.display = '';
}

// ===== UPDATE ENTIRE DASHBOARD =====
function updateDashboard() {
  const data = getCurrentData();

  // Update header badge
  document.getElementById('totalCallsBadge').textContent = data.totalCalls.toLocaleString();

  // Render all sections
  renderKPIs(data);
  drawTrendChart(data);
  drawIssueTypesChart(data);
  drawResolutionDonut(data);
  drawChannelChart(data);
  drawHeatmap(data);
  drawSentimentChart(data);
  renderCallLog(callLog, currentDistrict);
  renderAIModels(data);
  renderRankingTable(districtData);
}

// ===== LIVE CLOCK =====
function updateClock() {
  const now = new Date();
  document.getElementById('liveClock').textContent = now.toLocaleString('en-IN', {
    hour: '2-digit', minute: '2-digit', second: '2-digit',
    day: 'numeric', month: 'short', year: 'numeric'
  });
}

// ===== DATE RANGE HANDLER =====
function handleDateRange() {
  updateDashboard();
}

// ===== CSV EXPORT =====
function exportDashboard() {
  const data = getCurrentData();
  const districtName = currentDistrict || 'All_Districts';

  let csv = 'Metric,Value\n';
  csv += `District,${districtName}\n`;
  csv += `Total Calls,${data.totalCalls}\n`;
  csv += `Resolution Rate,${data.resolutionRate}%\n`;
  csv += `Avg Handle Time,${data.handleTime} min\n`;
  csv += `CSAT,${data.csat}\n`;
  csv += `Wait Time,${data.waitTime} min\n`;
  csv += `First Call Resolution,${data.firstCallResolution}%\n`;
  csv += `Escalation Rate,${data.escalationRate}%\n`;
  csv += '\nMonthly Volume\n';
  csv += 'Month,Calls\n';
  ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'].forEach((m, i) => {
    csv += `${m},${data.monthly[i]}\n`;
  });
  csv += '\nIssue Types\n';
  Object.entries(data.issues).forEach(([k, v]) => csv += `${k},${v}\n`);
  csv += '\nChannel Distribution\n';
  Object.entries(data.channels).forEach(([k, v]) => csv += `${k},${v}\n`);

  const blob = new Blob([csv], { type: 'text/csv' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = `AP_Call_Analytics_${districtName}_${new Date().toISOString().slice(0, 10)}.csv`;
  a.click();
}

// ===== WINDOW RESIZE HANDLER =====
let resizeTimer;
window.addEventListener('resize', () => {
  clearTimeout(resizeTimer);
  resizeTimer = setTimeout(() => {
    const data = getCurrentData();
    drawTrendChart(data);
  }, 200);
});

// ===== INITIALIZATION =====
document.addEventListener('DOMContentLoaded', () => {
  // Start live clock
  setInterval(updateClock, 1000);
  updateClock();

  // Render everything
  renderDistrictPills();
  updateDashboard();
  renderAgentTable(agentData);
});
