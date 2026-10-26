// ===================================================================
// charts.js — All chart rendering functions (Canvas + HTML-based)
// ===================================================================

// ===== TREND CHART (Canvas) =====
function drawTrendChart(data) {
  const canvas = document.getElementById('trendChart');
  const ctx = canvas.getContext('2d');
  const W = canvas.parentElement.clientWidth - 40;
  const H = 200;
  canvas.width = W * 2;
  canvas.height = H * 2;
  canvas.style.width = W + 'px';
  canvas.style.height = H + 'px';
  ctx.scale(2, 2);
  ctx.clearRect(0, 0, W, H);

  const months = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec','Jan*','Feb*','Mar*'];
  const values = [...data.monthly, ...data.forecast];
  const maxVal = Math.max(...values) * 1.15;
  const minVal = Math.min(...values) * 0.85;
  const padL = 55, padR = 15, padT = 15, padB = 35;
  const chartW = W - padL - padR;
  const chartH = H - padT - padB;

  function x(i) { return padL + (i / (values.length - 1)) * chartW; }
  function y(v) { return padT + (1 - (v - minVal) / (maxVal - minVal)) * chartH; }

  // Grid lines
  ctx.strokeStyle = 'rgba(255,255,255,0.04)';
  ctx.lineWidth = 1;
  for (let i = 0; i <= 5; i++) {
    const yy = padT + (i / 5) * chartH;
    ctx.beginPath();
    ctx.moveTo(padL, yy);
    ctx.lineTo(W - padR, yy);
    ctx.stroke();
    const val = Math.round(maxVal - (i / 5) * (maxVal - minVal));
    ctx.fillStyle = '#5a6478';
    ctx.font = '10px Inter, sans-serif';
    ctx.textAlign = 'right';
    ctx.fillText(val.toLocaleString(), padL - 8, yy + 3);
  }

  // Month labels
  ctx.fillStyle = '#5a6478';
  ctx.font = '10px Inter, sans-serif';
  ctx.textAlign = 'center';
  months.forEach((m, i) => {
    ctx.fillText(m, x(i), H - 8);
  });

  // Forecast zone background
  ctx.fillStyle = 'rgba(167,139,250,0.06)';
  ctx.fillRect(x(12), padT, x(14) - x(12), chartH);
  ctx.fillStyle = 'rgba(167,139,250,0.4)';
  ctx.font = '9px Inter, sans-serif';
  ctx.fillText('AI Forecast', (x(12) + x(14)) / 2, padT + 14);

  // Area fill for actual data
  const gradient = ctx.createLinearGradient(0, padT, 0, padT + chartH);
  gradient.addColorStop(0, 'rgba(34,211,238,0.15)');
  gradient.addColorStop(1, 'rgba(34,211,238,0.01)');
  ctx.fillStyle = gradient;
  ctx.beginPath();
  ctx.moveTo(x(0), y(values[0]));
  for (let i = 1; i <= 11; i++) {
    const cx1 = x(i - 1) + (x(i) - x(i - 1)) * 0.4;
    const cx2 = x(i) - (x(i) - x(i - 1)) * 0.4;
    ctx.bezierCurveTo(cx1, y(values[i - 1]), cx2, y(values[i]), x(i), y(values[i]));
  }
  ctx.lineTo(x(11), padT + chartH);
  ctx.lineTo(x(0), padT + chartH);
  ctx.closePath();
  ctx.fill();

  // Actual line (smooth bezier)
  ctx.strokeStyle = '#22d3ee';
  ctx.lineWidth = 2.5;
  ctx.lineJoin = 'round';
  ctx.beginPath();
  ctx.moveTo(x(0), y(values[0]));
  for (let i = 1; i <= 11; i++) {
    const cx1 = x(i - 1) + (x(i) - x(i - 1)) * 0.4;
    const cx2 = x(i) - (x(i) - x(i - 1)) * 0.4;
    ctx.bezierCurveTo(cx1, y(values[i - 1]), cx2, y(values[i]), x(i), y(values[i]));
  }
  ctx.stroke();

  // Forecast line (dashed)
  ctx.strokeStyle = '#a78bfa';
  ctx.lineWidth = 2;
  ctx.setLineDash([6, 4]);
  ctx.beginPath();
  ctx.moveTo(x(11), y(values[11]));
  for (let i = 12; i < 15; i++) {
    ctx.lineTo(x(i), y(values[i]));
  }
  ctx.stroke();
  ctx.setLineDash([]);

  // Data points
  for (let i = 0; i < values.length; i++) {
    ctx.fillStyle = i < 12 ? '#22d3ee' : '#a78bfa';
    ctx.beginPath();
    ctx.arc(x(i), y(values[i]), 3.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#0b0e14';
    ctx.beginPath();
    ctx.arc(x(i), y(values[i]), 1.5, 0, Math.PI * 2);
    ctx.fill();
  }
}

// ===== HORIZONTAL BAR CHART (Issue Types) =====
function drawIssueTypesChart(data) {
  const container = document.getElementById('issueTypesChart');
  const entries = Object.entries(data.issues).sort((a, b) => b[1] - a[1]);
  const maxVal = entries[0][1];
  const colors = ['#60a5fa', '#34d399', '#fbbf24', '#a78bfa', '#f87171', '#22d3ee', '#fb923c', '#f472b6', '#818cf8'];

  container.innerHTML = entries.map((e, i) => `
    <div style="display:flex;align-items:center;gap:10px;margin-bottom:10px;">
      <div style="width:100px;font-size:12px;color:var(--text-secondary);text-align:right;flex-shrink:0;">${e[0]}</div>
      <div style="flex:1;">
        <div class="progress-bar">
          <div class="progress-fill" style="width:${(e[1] / maxVal * 100)}%;background:${colors[i % colors.length]};"></div>
        </div>
      </div>
      <div style="width:50px;font-size:12px;color:var(--text-primary);font-weight:600;font-variant-numeric:tabular-nums;">${e[1].toLocaleString()}</div>
    </div>
  `).join('');
}

// ===== DONUT CHART (Resolution Status) =====
function drawResolutionDonut(data) {
  const canvas = document.getElementById('resolutionDonut');
  const ctx = canvas.getContext('2d');
  const W = 280, H = 220;
  canvas.width = W * 2;
  canvas.height = H * 2;
  canvas.style.width = W + 'px';
  canvas.style.height = H + 'px';
  ctx.scale(2, 2);
  ctx.clearRect(0, 0, W, H);

  const entries = Object.entries(data.resolutions);
  const total = entries.reduce((a, b) => a + b[1], 0);
  const colors = ['#34d399', '#fbbf24', '#f87171', '#a78bfa'];
  const cx = W / 2, cy = H / 2 - 5, r = 75, innerR = 50;

  let angle = -Math.PI / 2;
  entries.forEach((e, i) => {
    const slice = (e[1] / total) * Math.PI * 2;
    ctx.beginPath();
    ctx.arc(cx, cy, r, angle, angle + slice);
    ctx.arc(cx, cy, innerR, angle + slice, angle, true);
    ctx.closePath();
    ctx.fillStyle = colors[i];
    ctx.fill();
    angle += slice;
  });

  // Center text
  ctx.fillStyle = '#e8ecf4';
  ctx.font = 'bold 22px Inter, sans-serif';
  ctx.textAlign = 'center';
  ctx.fillText(total.toLocaleString(), cx, cy + 2);
  ctx.fillStyle = '#5a6478';
  ctx.font = '10px Inter, sans-serif';
  ctx.fillText('Total Calls', cx, cy + 18);

  // Legend
  const legend = document.getElementById('resolutionLegend');
  legend.innerHTML = entries.map((e, i) => `
    <div style="display:flex;align-items:center;gap:5px;font-size:12px;">
      <span style="width:8px;height:8px;border-radius:2px;background:${colors[i]};display:inline-block;"></span>
      <span style="color:var(--text-secondary);">${e[0]}</span>
      <span style="color:var(--text-primary);font-weight:600;">${Math.round(e[1]/total*100)}%</span>
    </div>
  `).join('');
}

// ===== CHANNEL CHART =====
function drawChannelChart(data) {
  const container = document.getElementById('channelChart');
  const entries = Object.entries(data.channels).sort((a, b) => b[1] - a[1]);
  const total = entries.reduce((a, b) => a + b[1], 0);
  const colors = ['#818cf8', '#34d399', '#fb923c', '#60a5fa', '#f472b6', '#fbbf24'];

  container.innerHTML = entries.map((e, i) => {
    const pct = (e[1] / total * 100).toFixed(1);
    return `
      <div style="display:flex;align-items:center;gap:12px;margin-bottom:12px;">
        <span style="font-size:20px;">${CHANNEL_ICONS[e[0]] || '📡'}</span>
        <div style="flex:1;">
          <div style="display:flex;justify-content:space-between;margin-bottom:4px;">
            <span style="font-size:13px;color:var(--text-primary);">${e[0]}</span>
            <span style="font-size:12px;color:var(--text-secondary);font-variant-numeric:tabular-nums;">${e[1].toLocaleString()} (${pct}%)</span>
          </div>
          <div class="progress-bar">
            <div class="progress-fill" style="width:${pct}%;background:${colors[i % colors.length]};"></div>
          </div>
        </div>
      </div>
    `;
  }).join('');
}

// ===== HOURLY HEATMAP =====
function drawHeatmap(data) {
  const container = document.getElementById('heatmapChart');
  const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
  const maxVal = Math.max(...data.heatmap.flat());
  const cellW = 28, cellH = 24, labelW = 40;

  let html = `<div style="display:inline-block;">`;

  // Hour labels
  html += `<div style="display:flex;padding-left:${labelW}px;margin-bottom:4px;">`;
  for (let h = 0; h < 24; h++) {
    html += `<div style="width:${cellW}px;text-align:center;font-size:10px;color:var(--text-muted);">${h}</div>`;
  }
  html += `</div>`;

  // Day rows
  data.heatmap.forEach((row, dayIdx) => {
    html += `<div style="display:flex;align-items:center;margin-bottom:2px;">`;
    html += `<div style="width:${labelW}px;font-size:11px;color:var(--text-secondary);font-weight:500;">${days[dayIdx]}</div>`;
    row.forEach(val => {
      const intensity = val / maxVal;
      const r = Math.round(96 + (34 - 96) * intensity);
      const g = Math.round(165 + (211 - 165) * intensity);
      const b = Math.round(250 + (153 - 250) * intensity);
      const opacity = 0.15 + intensity * 0.85;
      html += `<div style="width:${cellW - 2}px;height:${cellH - 2}px;margin:1px;border-radius:4px;background:rgba(${r},${g},${b},${opacity});display:flex;align-items:center;justify-content:center;font-size:9px;color:rgba(255,255,255,${intensity > 0.5 ? 0.9 : 0.3});" title="${days[dayIdx]} ${val} calls">${val > maxVal * 0.3 ? val : ''}</div>`;
    });
    html += `</div>`;
  });

  html += `</div>`;
  container.innerHTML = html;
}

// ===== SENTIMENT CHART =====
function drawSentimentChart(data) {
  const container = document.getElementById('sentimentChart');
  const total = Object.values(data.sentiment).reduce((a, b) => a + b, 0);

  container.innerHTML = Object.entries(data.sentiment).map(([key, val]) => {
    const pct = (val / total * 100).toFixed(1);
    const c = SENTIMENT_CONFIG[key];
    return `
      <div style="margin-bottom:16px;">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
          <span style="font-size:13px;color:var(--text-primary);">${c.icon} ${key}</span>
          <span style="font-size:13px;color:${c.color};font-weight:600;">${pct}%</span>
        </div>
        <div class="progress-bar" style="height:8px;">
          <div class="progress-fill" style="width:${pct}%;background:${c.color};border-radius:4px;"></div>
        </div>
        <div style="font-size:11px;color:var(--text-muted);margin-top:3px;">${val.toLocaleString()} calls</div>
      </div>
    `;
  }).join('');
}
