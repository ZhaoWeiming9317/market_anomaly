import pandas as pd
import numpy as np
from typing import Dict, Any, List
from ..base_analyzer import BaseBehavioralAnalyzer

class LossAversionAnalyzer(BaseBehavioralAnalyzer):
    """损失厌恶分析器
    
    损失厌恶理论：投资者对损失的敏感度约为收益的2-2.5倍
    表现为：
    1. 持有亏损股票时间过长（不愿止损）
    2. 过早卖出盈利股票（落袋为安）
    3. 在亏损时表现出更高的风险偏好
    """
    
    def __init__(self):
        super().__init__()
        self.weight = 0.25  # 在综合分析中的权重
    
    def analyze(self, 
                stock_data: pd.DataFrame, 
                market_data: pd.DataFrame = None,
                volume_data: pd.DataFrame = None,
                **kwargs) -> Dict[str, Any]:
        
        if len(stock_data) < 10:
            return self._create_insufficient_data_result()
        
        # 计算收益率
        stock_data = stock_data.copy()
        stock_data['returns'] = stock_data['close'].pct_change()
        stock_data['cumulative_returns'] = (1 + stock_data['returns']).cumprod() - 1
        
        # 分析损失厌恶相关指标
        signals = []
        
        # 1. 分析涨跌不对称性
        positive_returns = stock_data[stock_data['returns'] > 0]['returns']
        negative_returns = stock_data[stock_data['returns'] < 0]['returns']
        
        if len(positive_returns) > 0 and len(negative_returns) > 0:
            avg_gain = positive_returns.mean()
            avg_loss = abs(negative_returns.mean())
            loss_gain_ratio = avg_loss / avg_gain if avg_gain > 0 else 2.5
            
            signals.append({
                'type': 'loss_gain_asymmetry',
                'value': loss_gain_ratio,
                'description': f"平均损失与收益比率: {loss_gain_ratio:.2f} (理论值约2.5)",
                'is_anomaly': abs(loss_gain_ratio - 2.5) > 1.0
            })
        
        # 2. 分析成交量与价格变化的关系
        if 'volume' in stock_data.columns:
            volume_analysis = self._analyze_volume_price_relationship(stock_data)
            signals.extend(volume_analysis)
        
        # 3. 分析持续亏损期间的行为
        loss_period_analysis = self._analyze_loss_periods(stock_data)
        signals.extend(loss_period_analysis)
        
        # 4. 分析止损和止盈模式
        stop_pattern_analysis = self._analyze_stop_patterns(stock_data)
        signals.extend(stop_pattern_analysis)
        
        # 计算总体损失厌恶偏差程度
        bias_level = self._calculate_bias_level(signals)
        confidence = self.calculate_confidence(len(stock_data), stock_data['returns'].std())
        
        return {
            'analyzer': self.analyzer_name,
            'bias_level': bias_level,
            'confidence': confidence,
            'signals': signals,
            'description': self._generate_description(bias_level, signals),
            'recommendations': self._generate_recommendations(bias_level, signals),
            'timestamp': pd.Timestamp.now().isoformat()
        }
    
    def _analyze_volume_price_relationship(self, data: pd.DataFrame) -> List[Dict]:
        """分析成交量与价格变化的关系"""
        signals = []
        
        # 下跌时成交量是否异常放大（恐慌性抛售）
        down_days = data[data['returns'] < -0.02]  # 下跌超过2%的日子
        up_days = data[data['returns'] > 0.02]     # 上涨超过2%的日子
        
        if len(down_days) > 0 and len(up_days) > 0:
            avg_volume_down = down_days['volume'].mean()
            avg_volume_up = up_days['volume'].mean()
            
            volume_ratio = avg_volume_down / avg_volume_up if avg_volume_up > 0 else 1.0
            
            signals.append({
                'type': 'panic_selling_volume',
                'value': volume_ratio,
                'description': f"下跌日vs上涨日平均成交量比: {volume_ratio:.2f}",
                'is_anomaly': volume_ratio > 1.5  # 下跌时成交量明显放大
            })
        
        return signals
    
    def _analyze_loss_periods(self, data: pd.DataFrame) -> List[Dict]:
        """分析持续亏损期间的行为模式"""
        signals = []
        
        # 识别连续下跌期
        data['is_down'] = data['returns'] < 0
        data['loss_streak'] = data['is_down'].groupby((~data['is_down']).cumsum()).cumsum()
        
        max_loss_streak = data['loss_streak'].max()
        long_loss_periods = data[data['loss_streak'] >= 5]  # 连续5天以上下跌
        
        if len(long_loss_periods) > 0:
            # 在长期亏损期间，投资者是否表现出"赌徒谬误"
            avg_volume_in_loss = long_loss_periods['volume'].mean()
            avg_volume_overall = data['volume'].mean()
            
            volume_change_ratio = avg_volume_in_loss / avg_volume_overall if avg_volume_overall > 0 else 1.0
            
            signals.append({
                'type': 'loss_period_behavior',
                'value': max_loss_streak,
                'description': f"最长连续下跌天数: {max_loss_streak}天，期间成交量变化: {volume_change_ratio:.2f}",
                'is_anomaly': max_loss_streak > 7  # 超过一周的连续下跌
            })
        
        return signals
    
    def _analyze_stop_patterns(self, data: pd.DataFrame) -> List[Dict]:
        """分析止损和止盈模式"""
        signals = []
        
        # 计算回撤分析
        cumulative_returns = data['cumulative_returns']
        peak = cumulative_returns.expanding().max()
        drawdown = (cumulative_returns - peak) / (1 + peak)
        
        max_drawdown = drawdown.min()
        
        # 分析是否存在"处置效应"的迹象
        # 即：小盈利快速兑现，小亏损长期持有
        signals.append({
            'type': 'disposition_effect',
            'value': abs(max_drawdown),
            'description': f"最大回撤: {max_drawdown:.2%}",
            'is_anomaly': abs(max_drawdown) > 0.2  # 回撤超过20%可能表明不愿止损
        })
        
        return signals
    
    def _calculate_bias_level(self, signals: List[Dict]) -> float:
        """计算损失厌恶偏差程度"""
        if not signals:
            return 0.0
        
        bias_scores = []
        
        for signal in signals:
            if signal['type'] == 'loss_gain_asymmetry':
                # 偏离理论值2.5越远，偏差越大
                deviation = abs(signal['value'] - 2.5) / 2.5
                bias_scores.append(min(1.0, deviation))
            
            elif signal['type'] == 'panic_selling_volume':
                # 恐慌性抛售成交量比率
                bias_scores.append(min(1.0, max(0, signal['value'] - 1.0)))
            
            elif signal['type'] == 'disposition_effect':
                # 处置效应（不愿止损）
                bias_scores.append(min(1.0, signal['value'] * 2))  # 回撤转换为偏差分数
        
        return sum(bias_scores) / len(bias_scores) if bias_scores else 0.0
    
    def _generate_description(self, bias_level: float, signals: List[Dict]) -> str:
        """生成分析描述"""
        level_desc = {
            (0.0, 0.3): "损失厌恶偏差较低",
            (0.3, 0.6): "存在中等程度的损失厌恶偏差", 
            (0.6, 1.0): "存在明显的损失厌恶偏差"
        }
        
        for (low, high), desc in level_desc.items():
            if low <= bias_level < high:
                description = desc
                break
        else:
            description = "损失厌恶偏差程度极高"
        
        # 添加具体发现
        anomaly_count = sum(1 for s in signals if s.get('is_anomaly', False))
        if anomaly_count > 0:
            description += f"，发现{anomaly_count}个异常行为模式"
        
        return description
    
    def _generate_recommendations(self, bias_level: float, signals: List[Dict]) -> List[str]:
        """生成投资建议"""
        recommendations = []
        
        if bias_level > 0.6:
            recommendations.extend([
                "建议设定明确的止损位，避免因损失厌恶而过度持有亏损头寸",
                "制定系统性的盈利兑现策略，避免过早获利了结",
                "在投资决策中考虑预期效用理论，而非简单的盈亏金额"
            ])
        elif bias_level > 0.3:
            recommendations.extend([
                "注意监控投资组合的风险暴露，及时调整头寸",
                "建立定期回顾机制，评估投资决策的合理性"
            ])
        else:
            recommendations.append("当前投资行为较为理性，继续保持")
        
        # 根据具体信号添加针对性建议
        for signal in signals:
            if signal.get('is_anomaly'):
                if signal['type'] == 'panic_selling_volume':
                    recommendations.append("在市场恐慌时保持冷静，避免跟风抛售")
                elif signal['type'] == 'disposition_effect':
                    recommendations.append("重新评估止损策略，避免让小损失变成大损失")
        
        return recommendations
    
    def _create_insufficient_data_result(self) -> Dict[str, Any]:
        """数据不足时的返回结果"""
        return {
            'analyzer': self.analyzer_name,
            'bias_level': 0.0,
            'confidence': 0.0,
            'signals': [],
            'description': "数据不足，无法进行有效的损失厌恶分析",
            'recommendations': ["请提供更多历史数据以进行准确分析"],
            'timestamp': pd.Timestamp.now().isoformat()
        }
    
    def get_bias_description(self) -> str:
        """获取损失厌恶偏差的描述"""
        return """
        损失厌恶（Loss Aversion）是行为金融学中的核心概念，由卡尼曼和特沃斯基提出。
        
        核心观点：
        - 投资者对损失的心理感受强度约为等额收益的2-2.5倍
        - 表现为"持亏损、抛盈利"的处置效应
        - 在面临损失时，投资者往往变得更加风险偏好
        
        市场表现：
        - 下跌时成交量放大（恐慌性抛售）
        - 不愿止损，让小损失变成大损失
        - 获利时过早兑现，错失更大收益机会
        """
