from datetime import datetime
import pandas as pd
from typing import Dict, Any, List, Optional
from .base import DataSource
from .akshare_source import AKShareDataSource

class MultiDataSource(DataSource):
    """简化的数据源包装器 - 使用可靠的 AKShare 数据源"""
    
    def __init__(self):
        self.akshare = AKShareDataSource()
        self.source_name = "AKShare"
    
    def fetch_stock_data(self, symbol: str, start_date: datetime, end_date: datetime) -> pd.DataFrame:
        """获取股票数据"""
        return self.akshare.fetch_stock_data(symbol, start_date, end_date)
    
    def fetch_market_data(self) -> pd.DataFrame:
        """获取市场数据"""
        return self.akshare.fetch_market_data()
    
    def get_source_info(self) -> Dict[str, str]:
        """获取数据源信息"""
        akshare_info = self.akshare.get_source_info()
        return {
            "name": "AKShare Data Source",
            "type": akshare_info.get("type", "free_unlimited"),
            "description": akshare_info.get("description", "Free Chinese financial data"),
            "reliability": "high",
            "rate_limit": "unlimited",
            "active_source": self.source_name
        }
    
    def validate_data(self, data: pd.DataFrame) -> bool:
        """验证数据有效性"""
        return self.akshare.validate_data(data)
    
    def get_stock_info(self, symbol: str) -> Dict[str, Any]:
        """获取股票信息"""
        return self.akshare.get_stock_info(symbol)
    
    def get_source_status(self) -> Dict[str, str]:
        """检查数据源状态"""
        try:
            # 测试AKShare是否可用
            self.akshare.get_source_info()
            return {self.source_name: "available"}
        except Exception as e:
            return {self.source_name: f"error: {str(e)[:100]}"}
    
    def fetch_shareholder_data(self, date: str = None) -> pd.DataFrame:
        """获取股东人数和持股集中度数据"""
        return self.akshare.fetch_shareholder_data(date)
    
    def fetch_dragon_tiger_list(self) -> pd.DataFrame:
        """获取龙虎榜机构席位数据"""
        return self.akshare.fetch_dragon_tiger_list()
    
    def fetch_individual_stock_holders(self, symbol: str) -> Dict[str, Any]:
        """获取个股的股东结构信息"""
        return self.akshare.fetch_individual_stock_holders(symbol)
