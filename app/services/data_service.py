import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import ta
from typing import List, Dict, Any

class DataService:
    @staticmethod
    def fetch_stock_data(symbol: str, start_date: datetime, end_date: datetime) -> pd.DataFrame:
        """获取股票历史数据"""
        stock = yf.Ticker(symbol)
        df = stock.history(start=start_date, end=end_date)
        return df

    @staticmethod
    def calculate_technical_indicators(df: pd.DataFrame) -> pd.DataFrame:
        """计算技术指标"""
        # RSI
        df['RSI'] = ta.momentum.RSIIndicator(df['Close']).rsi()
        
        # MACD
        macd = ta.trend.MACD(df['Close'])
        df['MACD'] = macd.macd()
        df['MACD_Signal'] = macd.macd_signal()
        df['MACD_Hist'] = macd.macd_diff()
        
        # Moving Averages
        df['SMA_20'] = ta.trend.SMAIndicator(df['Close'], window=20).sma_indicator()
        df['SMA_50'] = ta.trend.SMAIndicator(df['Close'], window=50).sma_indicator()
        
        # Bollinger Bands
        bollinger = ta.volatility.BollingerBands(df['Close'])
        df['Bollinger_Upper'] = bollinger.bollinger_hband()
        df['Bollinger_Middle'] = bollinger.bollinger_mavg()
        df['Bollinger_Lower'] = bollinger.bollinger_lband()
        
        return df

    @staticmethod
    def detect_anomalies(df: pd.DataFrame) -> List[Dict[str, Any]]:
        """检测市场异常"""
        anomalies = []
        
        # 示例：检测价格突破布林带
        df['Upper_Break'] = df['Close'] > df['Bollinger_Upper']
        df['Lower_Break'] = df['Close'] < df['Bollinger_Lower']
        
        # 检测上突破
        upper_breaks = df[df['Upper_Break']].index
        for date in upper_breaks:
            anomalies.append({
                'date': date,
                'is_anomaly': True,
                'confidence_score': 0.8,
                'anomaly_type': 'price_breakout',
                'description': 'Price broke above upper Bollinger Band'
            })
        
        # 检测下突破
        lower_breaks = df[df['Lower_Break']].index
        for date in lower_breaks:
            anomalies.append({
                'date': date,
                'is_anomaly': True,
                'confidence_score': 0.8,
                'anomaly_type': 'price_breakdown',
                'description': 'Price broke below lower Bollinger Band'
            })
            
        return anomalies
