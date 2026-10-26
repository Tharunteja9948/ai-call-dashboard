// ===================================================================
// tables.js — Agent performance, call log, AI models, ranking tables
// ===================================================================

// ===== AGENT PERFORMANCE TABLE =====
function renderAgentTable(agentData) {
  const tbody = document.getElementById('agentTableBody');
  const sorted = [...agentData].sort((a, b) => b.csat - a.csat);

  tbody.innerHTML = sorted.map(a => {
    const perfColor = a.resolutionRate >= 90 ? 'var(--accent-green)' : a.resolutionRate >= 80 ? 'var(--accent-amber)' : 'var(--accent-red)';
    const perfLabel = a.resolutionRate >= 90 ? 'Excellent' : a.resolutionRate >= 80 ? 'Good' : 'Needs Training';
    const perfBg = a.resolutionRate >= 90 ? 'rgba(52,211,153,0.12)' : a.resolutionRate >= 80 ? 'rgba(251,191,36,0.12)' : 'rgba(248,113,113,0.12)';
    const initials = a.name.split(' ').map(n => n[0]).join('');

    return `
      <tr>
        <td>
          <div style="display:flex;align-items:center;gap:10px;">
            <div style="width:32px;height:32px;border-radius:8px;background:linear-gradient(135deg,rgba(96,165,250,0.2),rgba(167,139,250,0.2));display:flex;align-items:center;justify-content:center;font-size:13px;font-weight:600;color:var(--accent-blue);">${initials}</div>
            <div>
              <div style="font-weight:500;">${a.name}</div>
              <div style="font-size:11px;color:var(--text-muted);">${a.district}</div>
            </div>
          </div>
        </td>
        <td style="font-variant-numeric:tabular-nums;">${a.callsHandled}</td>
        <td>${a.avgDuration} min</td>
        <td>
          <div style="display:flex;align-items:center;gap:8px;">
            <div class="progress-bar" style="width:60px;">
              <div class="progress-fill" style="width:${a.resolutionRate}%;background:${perfColor};"></div>
            </div>
            <span style="font-variant-numeric:tabular-nums;">${a.resolutionRate}%</span>
          </div>
        </td>
        <td style="color:var(--accent-amber);font-weight:600;">⭐ ${a.csat}</td>
        <td><span class="status-badge" style="background:${perfBg};color:${perfColor};">${perfLabel}</span></td>
      </tr>
    `;
  }).join('');
}

// ===== CALL LOG TABLE =====
function renderCallLog(callLog, currentDistrict) {
  const tbody = document.getElementById('callLogBody');
  const filtered = currentDistrict ? callLog.filter(c => c.district === currentDistrict) : callLog;

  tbody.innerHTML = (filtered.length ? filtered : callLog.slice(0, 20)).map(c => `
    <tr>
      <td style="font-family:monospace;color:var(--accent-blue);font-size:12px;">${c.id}</td>
      <td style="color:var(--text-secondary);font-size:12px;">${c.time}</td>
      <td>${c.district}</td>
      <td>${c.channel}</td>
      <td>${c.issue}</td>
      <td style="font-variant-numeric:tabular-nums;">${c.duration}</td>
      <td><span class="status-badge" style="background:${SENTIMENT_BADGE_CONFIG[c.sentiment].bg};color:${SENTIMENT_BADGE_CONFIG[c.sentiment].color};">${c.sentiment}</span></td>
      <td><span class="status-badge" style="background:${STATUS_CONFIG[c.status].bg};color:${STATUS_CONFIG[c.status].color};">${c.status}</span></td>
    </tr>
  `).join('');
}

// ===== AI MODEL CARDS =====
function renderAIModels(data) {
  const totalCalls = data.totalCalls;
  const trend = data.monthly.length >= 2
    ? ((data.monthly[11] - data.monthly[0]) / data.monthly[0] * 100).toFixed(1)
    : 0;

  // ARIMA Time Series Model
  document.getElementById('modelCard1').innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:start;margin-bottom:16px;">
      <div>
        <div style="font-size:16px;font-weight:600;color:var(--accent-blue);">📈 ARIMA Time Series</div>
        <div style="font-size:12px;color:var(--text-muted);margin-top:4px;">Call volume forecasting model</div>
      </div>
      <span class="status-badge" style="background:rgba(52,211,153,0.12);color:var(--accent-green);">Active</span>
    </div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:16px;">
      <div>
        <div style="font-size:11px;color:var(--text-muted);margin-bottom:4px;">Accuracy (MAPE)</div>
        <div style="font-size:22px;font-weight:700;color:var(--accent-green);">94.2%</div>
      </div>
      <div>
        <div style="font-size:11px;color:var(--text-muted);margin-bottom:4px;">Forecast Horizon</div>
        <div style="font-size:22px;font-weight:700;color:var(--accent-blue);">3 Mo</div>
      </div>
    </div>
    <div style="font-size:12px;color:var(--text-secondary);line-height:1.6;">
      Uses 12-month historical call data with seasonal decomposition. Current trend: <span style="color:${trend > 0 ? 'var(--accent-green)' : 'var(--accent-red)'};">${trend > 0 ? '↑' : '↓'} ${Math.abs(trend)}%</span> YoY growth. Next month prediction: <strong style="color:var(--accent-purple);">${data.forecast[0]?.toLocaleString() || 'N/A'}</strong> calls.
    </div>
  `;

  // NLP Sentiment Engine
  const sentTotal = data.sentiment ? Object.values(data.sentiment).reduce((a, b) => a + b, 0) : 1;
  const posPct = data.sentiment ? Math.round(data.sentiment.Positive / sentTotal * 100) : 0;

  document.getElementById('modelCard2').innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:start;margin-bottom:16px;">
      <div>
        <div style="font-size:16px;font-weight:600;color:var(--accent-purple);">🧠 NLP Sentiment Engine</div>
        <div style="font-size:12px;color:var(--text-muted);margin-top:4px;">Real-time caller sentiment analysis</div>
      </div>
      <span class="status-badge" style="background:rgba(52,211,153,0.12);color:var(--accent-green);">Active</span>
    </div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:16px;">
      <div>
        <div style="font-size:11px;color:var(--text-muted);margin-bottom:4px;">F1 Score</div>
        <div style="font-size:22px;font-weight:700;color:var(--accent-green);">91.7%</div>
      </div>
      <div>
        <div style="font-size:11px;color:var(--text-muted);margin-bottom:4px;">Calls Analyzed</div>
        <div style="font-size:22px;font-weight:700;color:var(--accent-blue);">${totalCalls.toLocaleString()}</div>
      </div>
    </div>
    <div style="font-size:12px;color:var(--text-secondary);line-height:1.6;">
      Transformer-based model analyzing call transcripts in Telugu, Hindi, and English. Classifies into 4 sentiment categories. Positive sentiment at <strong style="color:var(--accent-green);">${posPct}%</strong>.
    </div>
  `;

  // XGBoost Classifier
  document.getElementById('modelCard3').innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:start;margin-bottom:16px;">
      <div>
        <div style="font-size:16px;font-weight:600;color:var(--accent-amber);">⚡ XGBoost Classifier</div>
        <div style="font-size:12px;color:var(--text-muted);margin-top:4px;">Escalation risk prediction</div>
      </div>
      <span class="status-badge" style="background:rgba(52,211,153,0.12);color:var(--accent-green);">Active</span>
    </div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:16px;">
      <div>
        <div style="font-size:11px;color:var(--text-muted);margin-bottom:4px;">AUC-ROC</div>
        <div style="font-size:22px;font-weight:700;color:var(--accent-green);">0.936</div>
      </div>
      <div>
        <div style="font-size:11px;color:var(--text-muted);margin-bottom:4px;">Escalation Rate</div>
        <div style="font-size:22px;font-weight:700;color:${data.escalationRate > 10 ? 'var(--accent-red)' : 'var(--accent-green)'};">${data.escalationRate}%</div>
      </div>
    </div>
    <div style="font-size:12px;color:var(--text-secondary);line-height:1.6;">
      Predicts call escalation probability using 23 features including call duration, issue type, time of day, and agent metrics. Enables proactive routing to senior agents. <strong style="color:var(--accent-amber);">Top predictors:</strong> handle time, repeat caller flag, sentiment score.
    </div>
  `;
}

// ===== DISTRICT RANKING TABLE =====
function renderRankingTable(districtData) {
  const tbody = document.getElementById('rankingTableBody');
  const entries = DISTRICTS.map(d => ({ name: d.name, ...districtData[d.name] }));
  entries.sort((a, b) => b.csat - a.csat);

  const medalMap = { 0: '🥇', 1: '🥈', 2: '🥉' };

  tbody.innerHTML = entries.map((d, i) => {
    const sentTotal = Object.values(d.sentiment).reduce((a, b) => a + b, 0);
    const posPct = Math.round(d.sentiment.Positive / sentTotal * 100);
    const trendPct = ((d.monthly[11] - d.monthly[0]) / d.monthly[0] * 100).toFixed(1);
    const trendColor = trendPct > 0 ? 'var(--accent-green)' : 'var(--accent-red)';

    return `
      <tr style="cursor:pointer;" onclick="selectDistrict('${d.name}')">
        <td style="font-weight:600;">${medalMap[i] || (i + 1)}</td>
        <td>
          <div style="font-weight:500;">${d.name}</div>
          <div style="font-size:11px;color:var(--text-muted);">${d.zone}</div>
        </td>
        <td style="font-variant-numeric:tabular-nums;">${d.totalCalls.toLocaleString()}</td>
        <td>
          <div style="display:flex;align-items:center;gap:6px;">
            <div class="progress-bar" style="width:50px;">
              <div class="progress-fill" style="width:${d.resolutionRate}%;background:${d.resolutionRate >= 80 ? 'var(--accent-green)' : 'var(--accent-amber)'};"></div>
            </div>
            ${d.resolutionRate}%
          </div>
        </td>
        <td>${d.handleTime} min</td>
        <td style="color:var(--accent-amber);font-weight:600;">⭐ ${d.csat}</td>
        <td>
          <span class="status-badge" style="background:${posPct >= 40 ? 'rgba(52,211,153,0.12)' : 'rgba(251,191,36,0.12)'};color:${posPct >= 40 ? 'var(--accent-green)' : 'var(--accent-amber)'};">
            ${posPct}% Positive
          </span>
        </td>
        <td style="font-variant-numeric:tabular-nums;">${d.forecast[0].toLocaleString()}</td>
        <td style="color:${trendColor};font-weight:600;">${trendPct > 0 ? '↑' : '↓'} ${Math.abs(trendPct)}%</td>
      </tr>
    `;
  }).join('');
}
