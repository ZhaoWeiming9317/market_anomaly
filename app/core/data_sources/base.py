from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from datetime import datetime
import pandas as pd

class DataSource(ABC):
    """数据源抽象基类"""
    
    @abstractmethod
    def fetch_stock_data(self, symbol: str, start_date: datetime, end_date: datetime) -> pd.DataFrame:
        """获取股票数据"""
        pass
    
    @abstractmethod
    def fetch_market_data(self) -> pd.DataFrame:
        """获取市场数据"""
        pass
    
    @abstractmethod
    def get_source_info(self) -> Dict[str, str]:
        """获取数据源信息"""
        pass
    
    @abstractmethod
    def validate_data(self, data: pd.DataFrame) -> bool:
        """验证数据有效性"""
        pass

class DataSourceFactory:
    """数据源工厂类"""
    
    _sources: Dict[str, DataSource] = {}
    
    @classmethod
    def register_source(cls, name: str, source: DataSource) -> None:
        """注册数据源"""
        cls._sources[name] = source
    
    @classmethod
    def get_source(cls, name: str) -> Optional[DataSource]:
        """获取数据源实例"""
        return cls._sources.get(name)
    
    @classmethod
    def list_sources(cls) -> List[str]:
        """列出所有可用的数据源"""
        return list(cls._sources.keys())
