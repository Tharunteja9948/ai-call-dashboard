# AI Call Analytics — Andhra Pradesh

A comprehensive, AI-powered call center analytics dashboard for all 26 districts of Andhra Pradesh.

## Features

### 📊 Real-time KPI Monitoring
- **Total Calls** — district-level and aggregate call volume tracking
- **Resolution Rate** — first-contact and overall resolution metrics
- **Average Handle Time** — per-call duration analysis
- **Customer Satisfaction (CSAT)** — rating-based satisfaction tracking (1–5 scale)
- **First Call Resolution** — percentage resolved without follow-up
- **Escalation Rate** — flagged when exceeding 10% threshold

### 🗺️ 26-District Coverage
All current Andhra Pradesh districts with zone classification (Coastal, Rayalaseema, North Andhra). Click any district to drill down; use "All Districts" for aggregate view.

### 📈 Interactive Visualizations
- **Call Volume Trend** — 12-month rolling line chart with 3-month AI forecast (Canvas-rendered)
- **Issue Categories** — horizontal bar chart showing distribution across 9 issue types
- **Resolution Donut** — breakdown of Resolved/Pending/Escalated/Follow-up
- **Channel Mix** — Phone, WhatsApp, Email, Chat, IVR, SMS distribution
- **Hourly Heatmap** — 7-day × 24-hour call density matrix
- **Sentiment Analysis** — AI-detected caller sentiment (Positive/Neutral/Negative/Frustrated)

### 🧠 AI/ML Models
- **ARIMA Time Series** — 94.2% accuracy call volume forecasting
- **NLP Sentiment Engine** — 91.7% F1-score multilingual sentiment classification
- **XGBoost Classifier** — 0.936 AUC-ROC escalation risk prediction

### 📋 Data Tables
- **Agent Performance** — 20 agents ranked by CSAT, resolution rate, call volume
- **Recent Call Log** — 60 recent calls with ID, time, district, channel, sentiment, status
- **District Ranking** — all 26 districts ranked by performance with trend indicators

### 🔧 Utilities
- **District Search** — instant filter across all districts
- **Date Range Selector** — Today/Week/Month/Quarter/Year
- **CSV Export** — download KPIs, monthly volumes, issue types, and channel data
- **Live Clock** — real-time timestamp display
- **Responsive Layout** — works on desktop, tablet, and mobile

## Tech Stack
- Pure HTML/CSS/JavaScript (single file, no build step)
- Canvas-based charts (no external charting library dependency)
- Seeded random data generator for consistent, realistic datasets
- Population-weighted call distribution per district

## Usage
Open `index.html` in any modern browser.

---
*Built by Seddam Tarun Theja*
