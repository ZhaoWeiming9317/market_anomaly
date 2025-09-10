import pandas as pd
import numpy as np
from typing import Dict, Any, List
from datetime import datetime
import ta  # 技术分析库

class MarketAnalysisService:
    """市场分析服务"""
    
    def __init__(self):
        pass
    
    def _clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """清理数据中的无效值"""
        # 替换无穷大值为 None
        df = df.replace([float('inf'), float('-inf')], None)
        # 将 NaN 值替换为 None（JSON兼容）
        df = df.where(pd.notnull(df), None)
        return df
    
    def calculate_technical_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """计算技术指标"""
        df = data.copy()
        
        try:
            # RSI (相对强弱指数)
            df['rsi'] = ta.momentum.RSIIndicator(df['close']).rsi()
            
            # MACD
            macd_indicator = ta.trend.MACD(df['close'])
            df['macd'] = macd_indicator.macd()
            df['macd_signal'] = macd_indicator.macd_signal()
            df['macd_histogram'] = macd_indicator.macd_diff()
            
            # 移动平均线
            df['sma_20'] = ta.trend.SMAIndicator(df['close'], window=20).sma_indicator()
            df['sma_50'] = ta.trend.SMAIndicator(df['close'], window=50).sma_indicator()
            df['ema_12'] = ta.trend.EMAIndicator(df['close'], window=12).ema_indicator()
            df['ema_26'] = ta.trend.EMAIndicator(df['close'], window=26).ema_indicator()
            
            # 布林带
            bollinger = ta.volatility.BollingerBands(df['close'])
            df['bb_upper'] = bollinger.bollinger_hband()
            df['bb_middle'] = bollinger.bollinger_mavg()
            df['bb_lower'] = bollinger.bollinger_lband()
            
            # 成交量指标 (简化版，因为ta库中可能没有VolumeSMAIndicator)
            df['volume_sma'] = df['volume'].rolling(window=20).mean()
            
            # 波动率
            df['atr'] = ta.volatility.AverageTrueRange(df['high'], df['low'], df['close']).average_true_range()
            
        except Exception as e:
            print(f"Error calculating technical indicators: {e}")
        
        # 清理无效值
        df = self._clean_data(df)
        return df
    
    def detect_price_anomalies(self, data: pd.DataFrame, window: int = 20, threshold: float = 2.0) -> List[Dict[str, Any]]:
        """检测价格异常"""
        anomalies = []
        
        # 计算滚动统计
        rolling_mean = data['close'].rolling(window=window).mean()
        rolling_std = data['close'].rolling(window=window).std()
        
        # 计算Z-score
        z_scores = (data['close'] - rolling_mean) / rolling_std
        
        # 识别异常点（排除NaN值）
        anomaly_mask = (np.abs(z_scores) > threshold) & (~z_scores.isna())
        
        for idx in data.index[anomaly_mask]:
            z_score_val = z_scores.loc[idx]
            if not np.isnan(z_score_val) and not np.isinf(z_score_val):
                anomalies.append({
                    'date': idx.strftime('%Y-%m-%d'),
                    'type': 'price_anomaly',
                    'value': float(data.loc[idx, 'close']),
                    'z_score': float(z_score_val),
                    'description': f"Price anomaly detected (z-score: {z_score_val:.2f})"
                })
        
        return anomalies
    
    def detect_volume_anomalies(self, data: pd.DataFrame, window: int = 20, threshold: float = 2.0) -> List[Dict[str, Any]]:
        """检测成交量异常"""
        anomalies = []
        
        # 使用对数变换来处理成交量的偏态分布
        log_volume = np.log(data['volume'] + 1)  # +1 避免log(0)
        
        rolling_mean = log_volume.rolling(window=window).mean()
        rolling_std = log_volume.rolling(window=window).std()
        
        z_scores = (log_volume - rolling_mean) / rolling_std

        anomaly_mask = (np.abs(z_scores) > threshold) & (~z_scores.isna())
        
        for idx in data.index[anomaly_mask]:
            z_score_val = z_scores.loc[idx]
            if not np.isnan(z_score_val) and not np.isinf(z_score_val):
                anomalies.append({
                    'date': idx.strftime('%Y-%m-%d'),
                    'type': 'volume_anomaly',
                    'value': int(data.loc[idx, 'volume']),
                    'z_score': float(z_score_val),
                    'description': f"Volume anomaly detected (z-score: {z_score_val:.2f})"
                })
        
        return anomalies
    
    def detect_pattern_anomalies(self, data: pd.DataFrame) -> List[Dict[str, Any]]:
        """检测价格模式异常"""
        anomalies = []
        
        # 计算日收益率
        returns = data['close'].pct_change()
        
        # 检测连续大幅波动
        large_moves = np.abs(returns) > 0.05  # 5%以上的日波动
        consecutive_moves = large_moves.rolling(window=3).sum() >= 3  # 连续3天大幅波动
        
        for idx in data.index[consecutive_moves]:
            anomalies.append({
                'date': idx.strftime('%Y-%m-%d'),
                'type': 'pattern_anomaly',
                'value': float(data.loc[idx, 'close']),
                'return': float(returns.loc[idx]),
                'description': "Consecutive large price movements detected"
            })
        
        # 检测突破布林带
        if 'bb_upper' in data.columns and 'bb_lower' in data.columns:
            upper_breakout = (data['close'] > data['bb_upper']) & (~data['bb_upper'].isna())
            lower_breakout = (data['close'] < data['bb_lower']) & (~data['bb_lower'].isna())
            
            for idx in data.index[upper_breakout]:
                bb_upper_val = data.loc[idx, 'bb_upper']
                if not np.isnan(bb_upper_val) and not np.isinf(bb_upper_val):
                    anomalies.append({
                        'date': idx.strftime('%Y-%m-%d'),
                        'type': 'bollinger_breakout',
                        'value': float(data.loc[idx, 'close']),
                        'bb_upper': float(bb_upper_val),
                        'description': "Price broke above upper Bollinger Band"
                    })
            
            for idx in data.index[lower_breakout]:
                bb_lower_val = data.loc[idx, 'bb_lower']
                if not np.isnan(bb_lower_val) and not np.isinf(bb_lower_val):
                    anomalies.append({
                        'date': idx.strftime('%Y-%m-%d'),
                        'type': 'bollinger_breakdown',
                        'value': float(data.loc[idx, 'close']),
                        'bb_lower': float(bb_lower_val),
                        'description': "Price broke below lower Bollinger Band"
                    })
        
        return anomalies
    
    def comprehensive_analysis(self, data: pd.DataFrame) -> Dict[str, Any]:
        """综合分析"""
        # 计算技术指标
        data_with_indicators = self.calculate_technical_indicators(data)
        
        # 检测各种异常
        price_anomalies = self.detect_price_anomalies(data_with_indicators)
        volume_anomalies = self.detect_volume_anomalies(data_with_indicators)
        pattern_anomalies = self.detect_pattern_anomalies(data_with_indicators)
        
        # 合并所有异常
        all_anomalies = price_anomalies + volume_anomalies + pattern_anomalies
        all_anomalies.sort(key=lambda x: x['date'])
        
        # 计算基本统计信息
        stats = {
            'total_days': len(data),
            'price_range': {
                'min': float(data['close'].min()),
                'max': float(data['close'].max()),
                'mean': float(data['close'].mean())
            },
            'volume_stats': {
                'min': int(data['volume'].min()),
                'max': int(data['volume'].max()),
                'mean': int(data['volume'].mean())
            },
            'volatility': float(data['close'].pct_change().std() * np.sqrt(252))  # 年化波动率
        }
        
        return {
            'statistics': stats,
            'anomalies': {
                'total_count': len(all_anomalies),
                'price_anomalies': len(price_anomalies),
                'volume_anomalies': len(volume_anomalies),
                'pattern_anomalies': len(pattern_anomalies),
                'details': all_anomalies
            },
            'technical_indicators': {
                'latest_rsi': float(data_with_indicators['rsi'].iloc[-1]) if pd.notna(data_with_indicators['rsi'].iloc[-1]) and not np.isinf(data_with_indicators['rsi'].iloc[-1]) else None,
                'latest_macd': float(data_with_indicators['macd'].iloc[-1]) if pd.notna(data_with_indicators['macd'].iloc[-1]) and not np.isinf(data_with_indicators['macd'].iloc[-1]) else None,
                'price_vs_sma20': float((data_with_indicators['close'].iloc[-1] / data_with_indicators['sma_20'].iloc[-1] - 1) * 100) if pd.notna(data_with_indicators['sma_20'].iloc[-1]) and not np.isinf(data_with_indicators['sma_20'].iloc[-1]) and data_with_indicators['sma_20'].iloc[-1] != 0 else None
            }
        }
