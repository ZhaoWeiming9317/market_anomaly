import pandas as pd
import numpy as np
from typing import Dict, Any, List
from .base_analyzer import BaseBehavioralAnalyzer

class HerdingBehaviorAnalyzer(BaseBehavioralAnalyzer):
    """羊群效应分析器 - 简化版
    
    羊群效应：投资者倾向于跟随大众行为，忽略自己的私有信息
    核心指标：价量协同度
    1. 价格涨跌与成交量变化的相关性 (价量协同性)
    2. 连续同向价格变动的天数 (趋势跟随)
    """
    
    def __init__(self):
        super().__init__()
        self.weight = 0.25
    
    def analyze(self, 
                stock_data: pd.DataFrame, 
                market_data: pd.DataFrame = None,
                volume_data: pd.DataFrame = None,
                **kwargs) -> Dict[str, Any]:
        
        if len(stock_data) < 10:  # 简化版需要更少数据
            return self._create_insufficient_data_result()
        
        # 计算核心指标
        herding_metrics = self._calculate_herding_metrics(stock_data)
        
        # 生成羊群效应信号
        signals = self._generate_herding_signals(herding_metrics)
        
        # 计算总体羊群强度
        bias_level = self._calculate_overall_herding_strength(herding_metrics)
        
        # 计算置信度
        confidence = self.calculate_confidence(len(stock_data))
        
        return {
            'analyzer': self.analyzer_name,
            'bias_level': bias_level,
            'confidence': confidence,
            'signals': signals,
            'metrics': herding_metrics,
            'description': self._generate_description(bias_level, herding_metrics),
            'recommendations': self._generate_recommendations(bias_level, herding_metrics),
            'timestamp': pd.Timestamp.now().isoformat()
        }
    
    def _calculate_herding_metrics(self, data: pd.DataFrame) -> Dict[str, float]:
        """计算羊群效应的核心指标"""
        data = data.copy()
        data['returns'] = data['close'].pct_change()
        
        metrics = {
            'price_volume_correlation': 0.0,
            'volume_amplification': 1.0,
            'trend_strength': 0.0,
            'momentum_consistency': 0.0,
            'direction_persistence': 0.0
        }
        
        # 指标1: 价量相关性
        if 'volume' in data.columns:
            data['volume_change'] = data['volume'].pct_change()
            data['abs_returns'] = abs(data['returns'])
            
            # 价格波动与成交量变化的相关性
            price_volume_corr = data['abs_returns'].corr(data['volume_change'])
            if not pd.isna(price_volume_corr):
                metrics['price_volume_correlation'] = abs(price_volume_corr)
            
            # 成交量放大倍数（大波动时的成交量 vs 平时）
            big_moves = data[abs(data['returns']) > data['returns'].std() * 1.5]
            if len(big_moves) > 0:
                avg_volume_big = big_moves['volume'].mean()
                avg_volume_normal = data['volume'].mean()
                if avg_volume_normal > 0:
                    metrics['volume_amplification'] = avg_volume_big / avg_volume_normal
        
        # 指标2: 群体跟随强度（更全面的羊群行为度量）
        returns_clean = data['returns'].dropna()
        if len(returns_clean) > 0:
            # 2.1 趋势一致性（近期价格变动的方向一致性）
            recent_returns = returns_clean.tail(10)  # 最近10天
            if len(recent_returns) > 0:
                up_days = (recent_returns > 0).sum()
                trend_consistency = max(up_days, len(recent_returns) - up_days) / len(recent_returns)
                metrics['trend_strength'] = trend_consistency
            
            # 2.2 动量聚集度（价格变化幅度的集中程度）
            abs_returns = abs(returns_clean)
            recent_abs_returns = abs_returns.tail(10)
            if len(recent_abs_returns) > 1:
                # 计算变动幅度的标准差，越小说明变动越一致
                momentum_consistency = 1 - min(1.0, recent_abs_returns.std() / recent_abs_returns.mean()) if recent_abs_returns.mean() > 0 else 0
                metrics['momentum_consistency'] = momentum_consistency
            else:
                metrics['momentum_consistency'] = 0
            
            # 2.3 方向持续性（结合方向和强度的综合指标）
            # 计算加权方向持续性：不仅看方向，还看变动的强度
            if len(returns_clean) >= 5:
                recent_5d = returns_clean.tail(5)
                direction_score = abs(recent_5d.sum()) / recent_5d.abs().sum() if recent_5d.abs().sum() > 0 else 0
                metrics['direction_persistence'] = direction_score
            else:
                metrics['direction_persistence'] = 0
        
        return metrics
    
    def _generate_herding_signals(self, metrics: Dict[str, float]) -> List[Dict]:
        """基于核心指标生成羊群效应信号"""
        signals = []
        
        # 信号1: 价量高度相关
        if metrics['price_volume_correlation'] > 0.6:
            signals.append({
                'type': 'high_price_volume_correlation',
                'value': metrics['price_volume_correlation'],
                'description': f"价量高度相关 ({metrics['price_volume_correlation']:.2f})",
                'strength': 'strong' if metrics['price_volume_correlation'] > 0.8 else 'moderate',
                'is_anomaly': True
            })
        
        # 信号2: 群体跟随行为
        if metrics['trend_strength'] > 0.7:
            signals.append({
                'type': 'high_trend_consistency',
                'value': metrics['trend_strength'],
                'description': f"趋势一致性达{metrics['trend_strength']:.1%}，显示群体跟随",
                'strength': 'strong' if metrics['trend_strength'] > 0.8 else 'moderate',
                'is_anomaly': True
            })
        
        # 信号3: 动量聚集效应
        if metrics['momentum_consistency'] > 0.6:
            signals.append({
                'type': 'momentum_clustering',
                'value': metrics['momentum_consistency'],
                'description': f"价格变动幅度高度一致({metrics['momentum_consistency']:.1%})",
                'strength': 'strong' if metrics['momentum_consistency'] > 0.8 else 'moderate',
                'is_anomaly': True
            })
        
        # 信号4: 方向持续性
        if metrics['direction_persistence'] > 0.7:
            signals.append({
                'type': 'direction_persistence',
                'value': metrics['direction_persistence'],
                'description': f"方向持续性强({metrics['direction_persistence']:.1%})",
                'strength': 'strong' if metrics['direction_persistence'] > 0.85 else 'moderate',
                'is_anomaly': True
            })
        
        # 信号5: 成交量异常放大
        if metrics['volume_amplification'] > 2.0:
            signals.append({
                'type': 'volume_amplification',
                'value': metrics['volume_amplification'],
                'description': f"波动时成交量放大{metrics['volume_amplification']:.1f}倍",
                'strength': 'strong' if metrics['volume_amplification'] > 3.0 else 'moderate',
                'is_anomaly': True
            })
        
        return signals
    
    def _calculate_overall_herding_strength(self, metrics: Dict[str, float]) -> str:
        """计算总体羊群效应强度"""
        score = 0
        
        # 价量相关性评分 (0-25分)
        correlation_score = min(25, metrics['price_volume_correlation'] * 25)
        score += correlation_score
        
        # 趋势一致性评分 (0-20分)
        trend_score = metrics['trend_strength'] * 20
        score += trend_score
        
        # 动量聚集度评分 (0-20分)  
        momentum_score = metrics['momentum_consistency'] * 20
        score += momentum_score
        
        # 方向持续性评分 (0-20分)
        direction_score = metrics['direction_persistence'] * 20
        score += direction_score
        
        # 成交量放大评分 (0-15分)
        volume_score = min(15, (metrics['volume_amplification'] - 1) * 7.5)
        score += volume_score
        
        # 根据总分判断强度
        if score >= 70:
            return 'high'
        elif score >= 45:
            return 'moderate'
        elif score >= 25:
            return 'low'
        else:
            return 'minimal'
    
    def _generate_description(self, bias_level: str, metrics: Dict[str, float]) -> str:
        """生成羊群效应描述"""
        descriptions = {
            'high': '🔴 强烈羊群效应：投资者表现出显著的跟风行为',
            'moderate': '🟡 中等羊群效应：存在一定程度的群体跟随行为',
            'low': '🟢 轻微羊群效应：个体决策相对独立',
            'minimal': '⚪ 无明显羊群效应：市场行为较为理性'
        }
        
        base_desc = descriptions.get(bias_level, descriptions['minimal'])
        
        # 添加具体指标说明
        details = []
        if metrics['price_volume_correlation'] > 0.5:
            details.append(f"价量相关性{metrics['price_volume_correlation']:.2f}")
        if metrics['trend_strength'] > 0.7:
            details.append(f"趋势一致性{metrics['trend_strength']:.1%}")
        if metrics['momentum_consistency'] > 0.6:
            details.append(f"动量聚集度{metrics['momentum_consistency']:.1%}")
        if metrics['direction_persistence'] > 0.7:
            details.append(f"方向持续性{metrics['direction_persistence']:.1%}")
        if metrics['volume_amplification'] > 1.5:
            details.append(f"成交量放大{metrics['volume_amplification']:.1f}倍")
        
        if details:
            base_desc += f"，主要表现：{', '.join(details)}"
        
        return base_desc
    
    def _generate_recommendations(self, bias_level: str, metrics: Dict[str, float]) -> List[str]:
        """生成针对羊群效应的建议"""
        recommendations = []
        
        if bias_level in ['high', 'moderate']:
            recommendations.extend([
                "🚨 当前存在羊群效应，建议保持独立思考",
                "📊 关注基本面分析，避免盲目跟风",
                "⏰ 考虑逆向投资机会，但需谨慎把握时机"
            ])
            
            if metrics['trend_strength'] > 0.85:
                recommendations.append("📈 趋势过度一致，可能接近转折点")
            
            if metrics['volume_amplification'] > 3.0:
                recommendations.append("📢 成交量异常放大，市场情绪可能过度")
                
        else:
            recommendations.extend([
                "✅ 当前羊群效应较弱，市场相对理性",
                "💡 可以关注技术面和基本面的综合信号",
                "📈 适合进行正常的趋势跟随策略"
            ])
        
        return recommendations
    
    def get_bias_description(self) -> str:
        """获取羊群效应的描述"""
        return ("羊群效应是指投资者倾向于跟随大众行为，忽略自己的私有信息。"
                "主要表现为价量高度同步、群体跟随、动量聚集等特征。")
