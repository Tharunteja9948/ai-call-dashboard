// ===================================================================
// data.js — Seeded random generator and realistic data generation
// ===================================================================

// ===== SEEDED RANDOM FOR CONSISTENT DATA =====
let _seed = 42;

function seededRandom() {
  _seed = (_seed * 16807 + 0) % 2147483647;
  return (_seed - 1) / 2147483646;
}

function randInt(min, max) {
  return Math.floor(seededRandom() * (max - min + 1)) + min;
}

function randFloat(min, max) {
  return +(seededRandom() * (max - min) + min).toFixed(2);
}

function pick(arr) {
  return arr[Math.floor(seededRandom() * arr.length)];
}

// ===== GENERATE DISTRICT DATA =====
function generateDistrictData() {
  const data = {};

  DISTRICTS.forEach(d => {
    const scale = POPULATION_SCALE[d.name] || 0.8;
    const baseCalls = Math.round(4800 * scale);

    // 12-month data with seasonal patterns
    const monthly = [];
    let val = baseCalls * 0.85;
    for (let i = 0; i < 12; i++) {
      val = Math.round(val * SEASONAL_MULTIPLIERS[i] * (0.97 + seededRandom() * 0.06));
      monthly.push(Math.max(val, 200));
    }

    // Forecast next 3 months using simple linear trend + seasonal
    const recentAvg = (monthly[9] + monthly[10] + monthly[11]) / 3;
    const trend = (monthly[11] - monthly[0]) / 12;
    const forecast = [
      Math.round(recentAvg + trend * 1 + seededRandom() * 50),
      Math.round(recentAvg + trend * 2 + seededRandom() * 70),
      Math.round(recentAvg + trend * 3 + seededRandom() * 90)
    ];

    const totalCalls = monthly.reduce((a, b) => a + b, 0);
    const resRate = randFloat(68, 94);
    const handleTime = randFloat(6.5, 18.2);
    const csat = randFloat(3.2, 4.8);
    const waitTime = randFloat(1.5, 6.5);
    const firstCallRes = randFloat(55, 85);
    const escalationRate = randFloat(3, 15);

    // Issue type distribution (realistic proportions)
    const issueWeights = [18, 22, 8, 15, 7, 5, 10, 12, 3];
    const issues = {};
    ISSUE_TYPES.forEach((type, i) => {
      issues[type] = Math.round(totalCalls * (issueWeights[i] + randFloat(-3, 3)) / 100);
    });

    // Channel distribution
    const channels = {};
    const channelWeights = [35, 25, 12, 18, 7, 3];
    CHANNELS.forEach((ch, i) => {
      channels[ch] = Math.round(totalCalls * (channelWeights[i] + randFloat(-4, 4)) / 100);
    });

    // Resolution breakdown
    const resolved = Math.round(totalCalls * resRate / 100);
    const pending = Math.round(totalCalls * randFloat(5, 12) / 100);
    const escalated = Math.round(totalCalls * escalationRate / 100);
    const followUp = totalCalls - resolved - pending - escalated;

    // Sentiment distribution
    const sentimentDist = {
      "Positive": Math.round(totalCalls * randFloat(28, 45) / 100),
      "Neutral": Math.round(totalCalls * randFloat(25, 35) / 100),
      "Negative": Math.round(totalCalls * randFloat(10, 22) / 100),
      "Frustrated": Math.round(totalCalls * randFloat(5, 12) / 100)
    };

    // Hourly heatmap (7 days x 24 hours)
    const heatmap = [];
    for (let day = 0; day < 7; day++) {
      const row = [];
      for (let hour = 0; hour < 24; hour++) {
        let base;
        if (hour >= 0 && hour <= 6) base = randInt(2, 15);
        else if (hour >= 7 && hour <= 8) base = randInt(20, 45);
        else if (hour >= 9 && hour <= 12) base = randInt(60, 100);
        else if (hour === 13) base = randInt(35, 55);
        else if (hour >= 14 && hour <= 17) base = randInt(55, 95);
        else if (hour >= 18 && hour <= 20) base = randInt(25, 50);
        else base = randInt(8, 25);
        // Weekend dip
        if (day >= 5) base = Math.round(base * 0.4);
        row.push(base);
      }
      heatmap.push(row);
    }

    data[d.name] = {
      zone: d.zone,
      totalCalls,
      monthly,
      forecast,
      resolutionRate: resRate,
      handleTime,
      csat,
      waitTime,
      firstCallResolution: firstCallRes,
      escalationRate,
      issues,
      channels,
      resolutions: {
        Resolved: resolved,
        Pending: pending,
        Escalated: escalated,
        "Follow-up": Math.max(followUp, 0)
      },
      sentiment: sentimentDist,
      heatmap
    };
  });

  return data;
}

// ===== GENERATE AGENT DATA =====
function generateAgentData() {
  return AGENTS.map(name => ({
    name,
    callsHandled: randInt(180, 650),
    avgDuration: randFloat(5.5, 14.8),
    resolutionRate: randFloat(72, 97),
    csat: randFloat(3.5, 4.9),
    district: pick(DISTRICTS).name
  }));
}

// ===== GENERATE CALL LOG =====
function generateCallLog(n = 60) {
  const logs = [];
  const now = new Date();
  for (let i = 0; i < n; i++) {
    const minutesAgo = randInt(1, 1440);
    const time = new Date(now - minutesAgo * 60000);
    logs.push({
      id: `AP${String(randInt(100000, 999999))}`,
      time: time.toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' }) +
            ', ' + time.toLocaleDateString('en-IN', { day: 'numeric', month: 'short' }),
      district: pick(DISTRICTS).name,
      channel: pick(CHANNELS),
      issue: pick(ISSUE_TYPES),
      duration: randFloat(2, 25) + ' min',
      sentiment: pick(SENTIMENTS),
      status: pick(STATUSES),
      _ts: time
    });
  }
  return logs.sort((a, b) => b._ts - a._ts);
}

// ===== AGGREGATE ALL DISTRICTS =====
function getAggregateData(districtData) {
  const agg = {
    totalCalls: 0,
    monthly: new Array(12).fill(0),
    forecast: [0, 0, 0],
    resolutionRate: 0,
    handleTime: 0,
    csat: 0,
    waitTime: 0,
    firstCallResolution: 0,
    escalationRate: 0,
    issues: {},
    channels: {},
    resolutions: { Resolved: 0, Pending: 0, Escalated: 0, "Follow-up": 0 },
    sentiment: { Positive: 0, Neutral: 0, Negative: 0, Frustrated: 0 },
    heatmap: Array.from({ length: 7 }, () => new Array(24).fill(0))
  };
  ISSUE_TYPES.forEach(t => agg.issues[t] = 0);
  CHANNELS.forEach(c => agg.channels[c] = 0);

  const n = DISTRICTS.length;
  DISTRICTS.forEach(d => {
    const dd = districtData[d.name];
    agg.totalCalls += dd.totalCalls;
    dd.monthly.forEach((v, i) => agg.monthly[i] += v);
    dd.forecast.forEach((v, i) => agg.forecast[i] += v);
    agg.resolutionRate += dd.resolutionRate;
    agg.handleTime += dd.handleTime;
    agg.csat += dd.csat;
    agg.waitTime += dd.waitTime;
    agg.firstCallResolution += dd.firstCallResolution;
    agg.escalationRate += dd.escalationRate;
    ISSUE_TYPES.forEach(t => agg.issues[t] += dd.issues[t]);
    CHANNELS.forEach(c => agg.channels[c] += dd.channels[c]);
    Object.keys(agg.resolutions).forEach(k => agg.resolutions[k] += dd.resolutions[k]);
    Object.keys(agg.sentiment).forEach(k => agg.sentiment[k] += dd.sentiment[k]);
    for (let day = 0; day < 7; day++)
      for (let hr = 0; hr < 24; hr++)
        agg.heatmap[day][hr] += dd.heatmap[day][hr];
  });

  agg.resolutionRate = +(agg.resolutionRate / n).toFixed(1);
  agg.handleTime = +(agg.handleTime / n).toFixed(1);
  agg.csat = +(agg.csat / n).toFixed(2);
  agg.waitTime = +(agg.waitTime / n).toFixed(1);
  agg.firstCallResolution = +(agg.firstCallResolution / n).toFixed(1);
  agg.escalationRate = +(agg.escalationRate / n).toFixed(1);
  return agg;
}
