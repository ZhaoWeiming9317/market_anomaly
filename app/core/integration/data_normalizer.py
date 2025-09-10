from typing import Dict, Any, List
import pandas as pd
from datetime import datetime
import numpy as np

class DataNormalizer:
    """数据标准化处理类"""
    
    @staticmethod
    def normalize_stock_data(data: pd.DataFrame) -> pd.DataFrame:
        """
        将不同来源的股票数据标准化为统一格式
        """
        standard_columns = {
            'date': 'datetime64[ns]',
            'open': 'float64',
            'high': 'float64',
            'low': 'float64',
            'close': 'float64',
            'volume': 'int64',
            'adj_close': 'float64'
        }
        
        # 确保所有必需的列都存在（除了date列，因为它可能在索引中）
        for col in standard_columns:
            if col == 'date':
                # date列可能在索引中，跳过检查
                continue
            if col not in data.columns:
                if col == 'adj_close':
                    data[col] = data['close']
                else:
                    raise ValueError(f"Missing required column: {col}")
        
        # 转换数据类型（除了date列）
        for col, dtype in standard_columns.items():
            if col == 'date':
                continue
            if col in data.columns:
                data[col] = data[col].astype(dtype)
        
        # 确保日期索引
        if not isinstance(data.index, pd.DatetimeIndex):
            if 'date' in data.columns:
                data.set_index('date', inplace=True)
            # 如果没有date列但索引已经是日期，保持原样
        
        return data
    
    @staticmethod
    def validate_data_quality(data: pd.DataFrame) -> Dict[str, Any]:
        """
        验证数据质量
        """
        quality_report = {
            'missing_values': {},
            'duplicates': 0,
            'gaps': [],
            'anomalies': {}
        }
        
        # 检查缺失值
        for column in data.columns:
            missing = data[column].isnull().sum()
            if missing > 0:
                quality_report['missing_values'][column] = missing
        
        # 检查重复数据
        quality_report['duplicates'] = data.index.duplicated().sum()
        
        # 检查时间序列gaps
        if isinstance(data.index, pd.DatetimeIndex):
            expected_range = pd.date_range(start=data.index.min(), end=data.index.max(), freq='B')
            missing_dates = expected_range.difference(data.index)
            quality_report['gaps'] = missing_dates.tolist()
        
        # 检查异常值 (使用IQR方法)
        for column in data.select_dtypes(include=['float64', 'int64']).columns:
            Q1 = data[column].quantile(0.25)
            Q3 = data[column].quantile(0.75)
            IQR = Q3 - Q1
            outliers = data[(data[column] < (Q1 - 1.5 * IQR)) | (data[column] > (Q3 + 1.5 * IQR))].shape[0]
            if outliers > 0:
                quality_report['anomalies'][column] = outliers
        
        return quality_report
