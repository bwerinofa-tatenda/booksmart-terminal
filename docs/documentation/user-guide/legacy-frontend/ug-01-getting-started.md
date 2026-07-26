# Section 1 — Getting Started

## 1.1 What is BookSmart?

### What it is
BookSmart is a real-time market intelligence dashboard built specifically for gold futures (GC) trading. It combines four data streams — live order flow, options analytics, economic calendar, and AI analysis — into a single interface. The goal is to give you a complete picture of what institutions are doing, before a move happens.

### How to use it
Open the dashboard in your browser. If you see live price data moving on the chart, BookSmart is connected to the backend and ready to use. If the chart is static, check that the backend is running and that your browser can reach the WebSocket server.

### Pro Tip
BookSmart is a confluence tool, not a signal machine. The strongest setups are the ones where multiple panels agree: a rising VPIN, buy program detected, options hedging pressure bullish, and an economic event approaching. One panel alone is noise; three panels in agreement is a setup.

---

## 1.2 System Requirements

### What it is
BookSmart runs in a modern web browser. The backend is a Python/Docker stack. The frontend communicates via WebSocket — no installation required on the user's machine.

### How to use it
- **Browser:** Chrome 120+, Firefox 120+, or Edge 120+. Safari is untested.
- **Screen:** Minimum 1280×800. The layout is optimised for 1920×1080.
- **Network:** The browser must reach the WebSocket server. On LAN, this is automatic. Over the internet, a VPN or reverse proxy is required.

The dark theme is default. Use the **sun/moon button** in the header to switch to light mode.

### Pro Tip
Pin the BookSmart tab. The WebSocket reconnects automatically after a network drop — you do not need to refresh the page.

---

## 1.3 Dashboard Overview

### What it is
The dashboard is divided into three zones:
- **Header bar** — current time, killzone status, and hedging pressure
- **Central view** — price chart (top), CVD chart + large trade tracker + UOA panel (bottom)
- **Right sidebar** — program gauge, VPIN monitor, signals, and market brief

Each zone updates in real time as events arrive from the backend.

### How to use it
Spend your first session just watching. Observe how the price chart correlates with the CVD chart below it. Notice when the **VPIN Monitor** changes colour. Notice when the **Program Gauge** flips from neutral to buy/sell. Your intuition for how these panels relate to each other builds quickly with live data.

### Pro Tip
The right sidebar panels are collapsible — click the header of any panel to collapse it. If you are in a trade, collapse **Market Brief** and **Signals** to reduce visual noise and focus on the real-time charts and VPIN.

---

## 1.4 Connecting to a Live Backend

### What it is
The frontend reads `VITE_WS_URL` to know where the backend WebSocket is. Without this variable, it falls back to mock data (coloured dots labelled "Mock").

### How to use it
1. Open `client/.env.local` (create it if it doesn't exist)
2. Set `VITE_WS_URL=ws://your-server-ip:8765`
3. Restart the dev server or rebuild the frontend

When connected to a live backend, the dashboard title bar will not show any mock indicators and all data will update in real time.

### Pro Tip
If the chart shows data but the **Market Brief** panel is empty, the AI pipeline is not configured (missing API keys). The market data, VPIN, and indicators will all work without AI — only signals and briefs require API keys.
