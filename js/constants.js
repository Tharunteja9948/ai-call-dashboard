// ===================================================================
// constants.js — All static configuration and reference data
// ===================================================================

// All 26 current Andhra Pradesh districts
const DISTRICTS = [
  { name: "Anantapur", zone: "Rayalaseema" },
  { name: "Annamayya", zone: "Rayalaseema" },
  { name: "Bapatla", zone: "Coastal" },
  { name: "Chittoor", zone: "Rayalaseema" },
  { name: "East Godavari", zone: "Coastal" },
  { name: "Eluru", zone: "Coastal" },
  { name: "Guntur", zone: "Coastal" },
  { name: "Kakinada", zone: "Coastal" },
  { name: "Konaseema", zone: "Coastal" },
  { name: "Krishna", zone: "Coastal" },
  { name: "Kurnool", zone: "Rayalaseema" },
  { name: "Nandyal", zone: "Rayalaseema" },
  { name: "NTR", zone: "Coastal" },
  { name: "Palnadu", zone: "Coastal" },
  { name: "Parvathipuram Manyam", zone: "North Andhra" },
  { name: "Prakasam", zone: "Coastal" },
  { name: "Nellore", zone: "Coastal" },
  { name: "Srikakulam", zone: "North Andhra" },
  { name: "Tirupati", zone: "Rayalaseema" },
  { name: "Visakhapatnam", zone: "North Andhra" },
  { name: "Vizianagaram", zone: "North Andhra" },
  { name: "West Godavari", zone: "Coastal" },
  { name: "Alluri Sitharama Raju", zone: "North Andhra" },
  { name: "Anakapalli", zone: "North Andhra" },
  { name: "Kadapa", zone: "Rayalaseema" },
  { name: "Sri Sathya Sai", zone: "Rayalaseema" }
];

// Issue categories tracked in the call center
const ISSUE_TYPES = [
  "Billing", "Technical", "Account", "Service Quality",
  "Refund", "Password Reset", "New Connection", "Complaint", "General Inquiry"
];

// Communication channels
const CHANNELS = ["Phone", "WhatsApp", "Email", "Chat", "IVR", "SMS"];

// AI-detected sentiment categories
const SENTIMENTS = ["Positive", "Neutral", "Negative", "Frustrated"];

// Call resolution statuses
const STATUSES = ["Resolved", "Pending", "Escalated", "Follow-up"];

// Call center agents
const AGENTS = [
  "Ravi Kumar", "Priya Sharma", "Suresh Reddy", "Lakshmi Devi", "Venkat Rao",
  "Anjali Gupta", "Ramesh Babu", "Sai Priya", "Kiran Kumar", "Meena Kumari",
  "Arun Teja", "Divya Sri", "Naveen Chandra", "Pallavi Reddy", "Raj Sekhar",
  "Swathi Naidu", "Harish Varma", "Deepika Sai", "Manoj Kumar", "Bhavani Devi"
];

// Population-based scaling for realistic call volume per district
const POPULATION_SCALE = {
  "Visakhapatnam": 1.8, "East Godavari": 1.5, "Guntur": 1.4, "Krishna": 1.3,
  "Chittoor": 1.2, "Kurnool": 1.2, "Anantapur": 1.1, "Nellore": 1.1,
  "Prakasam": 1.0, "West Godavari": 1.0, "Srikakulam": 0.95, "Kadapa": 0.9,
  "Vizianagaram": 0.85, "Tirupati": 1.15, "Kakinada": 1.05, "Eluru": 0.9,
  "NTR": 1.1, "Bapatla": 0.8, "Palnadu": 0.85, "Konaseema": 0.75,
  "Nandyal": 0.8, "Annamayya": 0.7, "Parvathipuram Manyam": 0.65,
  "Alluri Sitharama Raju": 0.55, "Anakapalli": 0.85, "Sri Sathya Sai": 0.7
};

// Seasonal multipliers (Jan–Dec): higher in summer and festival season
const SEASONAL_MULTIPLIERS = [0.92, 0.95, 1.08, 1.12, 1.15, 1.10, 0.95, 0.90, 0.88, 1.05, 1.10, 1.02];

// Channel icons for UI display
const CHANNEL_ICONS = {
  "Phone": "📞", "WhatsApp": "💬", "Email": "📧",
  "Chat": "🗨️", "IVR": "🔊", "SMS": "📱"
};

// Sentiment display config
const SENTIMENT_CONFIG = {
  "Positive":   { color: '#34d399', icon: '😊' },
  "Neutral":    { color: '#60a5fa', icon: '😐' },
  "Negative":   { color: '#fbbf24', icon: '😟' },
  "Frustrated": { color: '#f87171', icon: '😤' }
};

// Status display config
const STATUS_CONFIG = {
  "Resolved":  { color: '#34d399', bg: 'rgba(52,211,153,0.12)' },
  "Pending":   { color: '#fbbf24', bg: 'rgba(251,191,36,0.12)' },
  "Escalated": { color: '#f87171', bg: 'rgba(248,113,113,0.12)' },
  "Follow-up": { color: '#a78bfa', bg: 'rgba(167,139,250,0.12)' }
};

// Sentiment display config (with background)
const SENTIMENT_BADGE_CONFIG = {
  "Positive":   { color: '#34d399', bg: 'rgba(52,211,153,0.12)' },
  "Neutral":    { color: '#60a5fa', bg: 'rgba(96,165,250,0.12)' },
  "Negative":   { color: '#fbbf24', bg: 'rgba(251,191,36,0.12)' },
  "Frustrated": { color: '#f87171', bg: 'rgba(248,113,113,0.12)' }
};
