import pandas as pd
from typing import Dict, Any
from .behavioral_finance.anchoring_bias import AnchoringBiasAnalyzer
from .behavioral_finance.herding_behavior import HerdingBehaviorAnalyzer

class BehavioralFinanceService:
    """简化的行为金融学分析服务"""
    
    def __init__(self):
        self.anchoring_analyzer = AnchoringBiasAnalyzer()
        self.herding_analyzer = HerdingBehaviorAnalyzer()
    
    def analyze_anchoring_bias(self, 
                               stock_data: pd.DataFrame,
                               analysis_period: int = 252,
                               time_decay_factor: float = 0.1) -> Dict[str, Any]:
        """分析锚定效应
        
        Args:
            stock_data: 股票数据
            analysis_period: 分析周期（天数）
            time_decay_factor: 时间衰减因子（越大衰减越快）
        """
        return self.anchoring_analyzer.analyze(
            stock_data=stock_data,
            analysis_period=analysis_period,
            time_decay_factor=time_decay_factor
        )
    
    def analyze_herding_behavior(self, 
                                 stock_data: pd.DataFrame) -> Dict[str, Any]:
        """分析羊群效应
        
        Args:
            stock_data: 股票数据
        """
        return self.herding_analyzer.analyze(stock_data=stock_data)
    
    def get_analyzer_info(self) -> Dict[str, str]:
        """获取分析器信息"""
        return {
            "name": "行为金融学分析服务",
            "version": "1.0.0", 
            "analyzers": ["锚定效应分析器", "羊群效应分析器"],
            "description": "基于价量协同度的简化羊群效应分析和基于历史最高点的锚定效应分析"
        }
