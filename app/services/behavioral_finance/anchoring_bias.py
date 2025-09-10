import pandas as pd
import numpy as np
from typing import Dict, Any, List

class AnchoringBiasAnalyzer:
    """简化的锚定效应分析器
    
    专注于两个核心指标：
    1. 历史最高点价格
    2. 距离最高点的天数
    
    通过这两个因素评估投资者的锚定程度
    """
    
    def __init__(self):
        self.analyzer_name = "AnchoringBias"
    
    def analyze(self, 
                stock_data: pd.DataFrame,
                analysis_period: int = 252,  # 分析周期，默认252天（1年）
                time_decay_factor: float = 0.1,  # 时间衰减因子
                **kwargs) -> Dict[str, Any]:
        
        if len(stock_data) < 10:
            return self._create_insufficient_data_result()
        
        # 确保数据按日期排序
        stock_data = stock_data.copy().sort_index()
        
        # 限制分析周期
        if len(stock_data) > analysis_period:
            stock_data = stock_data.tail(analysis_period)
        
        # 核心分析：历史最高点 + 时间距离
        anchor_analysis = self._analyze_historical_high_anchor(stock_data, time_decay_factor)
        
        return {
            'analyzer': self.analyzer_name,
            'analysis_period': len(stock_data),
            'anchor_analysis': anchor_analysis,
            'summary': self._generate_summary(anchor_analysis),
            'timestamp': pd.Timestamp.now().isoformat(),
            'parameters': {
                'analysis_period': analysis_period,
                'time_decay_factor': time_decay_factor
            }
        }
    
    def _analyze_historical_high_anchor(self, data: pd.DataFrame, time_decay_factor: float) -> Dict[str, Any]:
        """分析历史最高点锚定效应
        
        核心逻辑：
        1. 找到历史最高点价格
        2. 计算距离最高点的天数
        3. 评估锚定强度 = f(价格差距, 时间距离)
        """
        
        # 找到历史最高点
        high_idx = data['high'].idxmax()
        historical_high = data['high'].max()
        current_price = data['close'].iloc[-1]
        
        # 计算时间距离（天数）
        days_since_high = len(data) - data.index.get_loc(high_idx) - 1
        
        # 价格相对位置（当前价格 vs 历史最高点）
        price_ratio = current_price / historical_high
        price_gap_percent = (1 - price_ratio) * 100  # 距离最高点的百分比
        
        # 时间衰减效应：时间越长，锚定效应越弱
        time_decay = np.exp(-time_decay_factor * days_since_high / 30)  # 30天为一个衰减单位
        
        # 锚定强度计算
        # 如果价格离最高点很近 + 时间不长 = 强锚定
        # 如果价格离最高点很远 + 时间很长 = 弱锚定
        anchor_strength = self._calculate_anchor_strength(price_gap_percent, days_since_high, time_decay)
        
        # 判断锚定状态
        anchor_status = self._determine_anchor_status(price_ratio, days_since_high)
        
        return {
            'historical_high': {
                'price': round(historical_high, 2),
                'date': high_idx.strftime('%Y-%m-%d'),
                'days_ago': days_since_high
            },
            'current_status': {
                'price': round(current_price, 2),
                'price_ratio': round(price_ratio, 4),
                'gap_percent': round(price_gap_percent, 2)
            },
            'anchor_metrics': {
                'time_decay': round(time_decay, 3),
                'anchor_strength': round(anchor_strength, 3),
                'status': anchor_status
            },
            'interpretation': self._interpret_anchoring(price_ratio, days_since_high, anchor_strength)
        }
    
    def _calculate_anchor_strength(self, price_gap_percent: float, days_since_high: int, time_decay: float) -> float:
        """计算锚定强度
        
        Args:
            price_gap_percent: 价格距离最高点的百分比
            days_since_high: 距离最高点的天数
            time_decay: 时间衰减因子
        """
        # 价格因子：距离越近，锚定越强
        price_factor = max(0, 1 - price_gap_percent / 50)  # 50%作为基准
        
        # 时间因子：时间越短，锚定越强
        time_factor = time_decay
        
        # 综合锚定强度 (0-1)
        anchor_strength = (price_factor * 0.6 + time_factor * 0.4)
        
        return min(1.0, max(0.0, anchor_strength))
    
    def _determine_anchor_status(self, price_ratio: float, days_since_high: int) -> str:
        """确定锚定状态"""
        if price_ratio >= 0.95:  # 接近历史高点
            if days_since_high <= 30:
                return "强锚定-近期新高"
            else:
                return "中等锚定-历史高位"
        elif price_ratio >= 0.8:  # 80%-95%区间
            if days_since_high <= 60:
                return "中等锚定-高位回调"
            else:
                return "弱锚定-历史高位"
        else:  # 低于80%
            if days_since_high <= 90:
                return "弱锚定-显著回调"
            else:
                return "无明显锚定"
    
    def _interpret_anchoring(self, price_ratio: float, days_since_high: int, anchor_strength: float) -> str:
        """解释锚定效应"""
        if anchor_strength > 0.7:
            return f"强烈的锚定效应：当前价格({price_ratio:.1%})仍受{days_since_high}天前历史高点强烈影响"
        elif anchor_strength > 0.4:
            return f"中等锚定效应：价格在{days_since_high}天内仍显示对历史高点的依赖"
        elif anchor_strength > 0.2:
            return f"弱锚定效应：历史高点影响减弱，价格开始独立运行"
        else:
            return f"无明显锚定：{days_since_high}天前的高点已失去参考意义"
    
    def _generate_summary(self, anchor_analysis: Dict[str, Any]) -> str:
        """生成简洁的分析总结"""
        high_info = anchor_analysis['historical_high']
        current_info = anchor_analysis['current_status']
        metrics = anchor_analysis['anchor_metrics']
        
        return f"历史高点{high_info['price']}元({high_info['days_ago']}天前)，当前{current_info['price']}元(距高点{current_info['gap_percent']:.1f}%)，锚定强度{metrics['anchor_strength']:.1f}，状态：{metrics['status']}"
    
    def _create_insufficient_data_result(self) -> Dict[str, Any]:
        """数据不足时的返回结果"""
        return {
            'analyzer': self.analyzer_name,
            'analysis_period': 0,
            'anchor_analysis': {},
            'summary': "数据不足，无法进行锚定效应分析（需要至少10个交易日数据）",
            'timestamp': pd.Timestamp.now().isoformat(),
            'parameters': {}
        }
