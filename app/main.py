from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api import simple_endpoints

app = FastAPI(
    title="Market Anomaly Analysis Platform",
    description="A platform for analyzing financial market anomalies",
    version="1.0.0"
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 包含 API 路由
app.include_router(simple_endpoints.router, prefix="/api")

@app.get("/")
async def root():
    return {
        "message": "Welcome to Market Anomaly Analysis Platform API",
        "version": "1.0.0",
        "endpoints": {
            "health_check": "/api/",
            "stock_data": "/api/stock/{symbol}",
            "analysis": "/api/analysis/{symbol}",
            "technical_indicators": "/api/indicators/{symbol}",
            "market_overview": "/api/market/overview",
            "market_shareholders": "/api/market/shareholders",
            "dragon_tiger_list": "/api/market/dragon-tiger",
            "stock_structure": "/api/stock/{symbol}/structure",
            "anchoring_bias": "/api/behavior/anchoring/{symbol}",
            "data_sources": "/api/sources/status"
        }
    }
