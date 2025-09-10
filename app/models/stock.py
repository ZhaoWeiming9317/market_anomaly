from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional

class StockData(BaseModel):
    symbol: str
    date: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int
    
class TechnicalIndicators(BaseModel):
    symbol: str
    date: datetime
    rsi: Optional[float] = None
    macd: Optional[float] = None
    macd_signal: Optional[float] = None
    macd_hist: Optional[float] = None
    sma_20: Optional[float] = None
    sma_50: Optional[float] = None
    bollinger_upper: Optional[float] = None
    bollinger_middle: Optional[float] = None
    bollinger_lower: Optional[float] = None

class AnomalyResult(BaseModel):
    symbol: str
    date: datetime
    is_anomaly: bool
    confidence_score: float
    anomaly_type: str
    description: str
