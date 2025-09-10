from abc import ABC, abstractmethod
from typing import Dict, Any, List
import pandas as pd
from datetime import datetime

class BaseBehavioralAnalyzer(ABC):
    """行为金融学分析器基类"""
    
    def __init__(self):
        self.analyzer_name = self.__class__.__name__.replace('Analyzer', '')
        self.weight = 1.0  # 在综合分析中的权重
    
    @abstractmethod
    def analyze(self, 
                stock_data: pd.DataFrame, 
                market_data: pd.DataFrame = None,
                volume_data: pd.DataFrame = None,
                **kwargs) -> Dict[str, Any]:
        """
        分析特定的行为金融学现象
        
        Args:
            stock_data: 股票价格数据 (OHLCV)
            market_data: 市场数据
            volume_data: 成交量相关数据
            **kwargs: 其他参数
            
        Returns:
            分析结果字典，包含:
            - bias_level: 偏差程度 (0-1)
            - confidence: 置信度 (0-1)
            - signals: 具体信号列表
            - description: 文字描述
            - recommendations: 建议
        """
        pass
    
    @abstractmethod
    def get_bias_description(self) -> str:
        """获取该心理偏差的描述"""
        pass
    
    def normalize_score(self, raw_score: float, min_val: float = 0, max_val: float = 1) -> float:
        """将原始分数标准化到0-1范围"""
        if max_val == min_val:
            return 0.5
        return max(0, min(1, (raw_score - min_val) / (max_val - min_val)))
    
    def calculate_confidence(self, data_points: int, volatility: float = None) -> float:
        """计算分析置信度"""
        # 基于数据点数量的置信度
        data_confidence = min(1.0, data_points / 30)
        
        # 如果有波动率数据，波动率越低置信度越高
        if volatility is not None:
            volatility_confidence = max(0.1, 1 - min(volatility, 1.0))
            return (data_confidence + volatility_confidence) / 2
        
        return data_confidence
