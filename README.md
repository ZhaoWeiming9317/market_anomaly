# Financial Market Anomaly Detection Platform

English | [简体中文](./README.zh-CN.md)

A full-stack financial market anomaly analysis platform built with **Python (FastAPI)** and a web frontend. It ingests open-source market data via **AKShare**, normalizes multi-source feeds, computes technical indicators, and detects price, volume, and pattern anomalies via a clean RESTful API.

## Key Features

- **Open Market Data Ingestion**: Extensible multi-source data layer powered by AKShare.
- **Technical Indicators**: Built-in calculation of RSI, MACD, Bollinger Bands, and related indicators.
- **Anomaly Detection**: Automated detection for price spikes, unusual volume, and pattern anomalies.
- **Layered Architecture**: Clean separation across data ingestion, data normalization/integration, analysis services, and REST API endpoints.

## Tech Stack

- **Backend**: Python, FastAPI, Uvicorn
- **Data & Analytics**: AKShare, Pandas, NumPy, TA-Lib / `ta`
- **Frontend**: Web dashboard (`frontend/`)

## Quick Start

### 1. Install Backend Dependencies

```bash
pip install -r requirements.txt
```

### 2. Start the Backend API Server

```bash
uvicorn app.main:app --reload
```

### 3. Start the Frontend

```bash
cd frontend
npm install
npm start
```

## Project Structure

```text
market_anomaly/
├── app/
│   ├── api/
│   │   └── simple_endpoints.py   # REST API routes
│   ├── core/
│   │   ├── data_sources/         # Base & AKShare multi-source adapters
│   │   └── integration/          # Data normalization layer
│   ├── models/                   # Stock & market data models
│   ├── services/                 # Anomaly analysis services
│   └── main.py                   # FastAPI entrypoint
├── frontend/                     # Web UI
├── start.sh / stop.sh            # Convenience launch scripts
└── requirements.txt
```

## API Endpoints

- `GET /` — Service info
- `GET /api/` — Health check
- `GET /api/sources/status` — Data source status
- `GET /api/stock/{symbol}?days=N` — Historical stock data
- `GET /api/analysis/{symbol}?days=N` — Anomaly analysis report
- `GET /api/indicators/{symbol}?days=N` — Technical indicators
- `GET /api/market/overview` — Market overview

## License

[MIT](./LICENSE)
