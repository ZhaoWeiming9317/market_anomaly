from fastapi import APIRouter, HTTPException
from datetime import datetime, timedelta
from typing import Dict, Any
import pandas as pd
import numpy as np
from ..core.data_sources.multi_source import MultiDataSource
from ..core.integration.data_normalizer import DataNormalizer
from ..services.analysis_service import MarketAnalysisService
from ..services.market_structure_service import MarketStructureService
from ..services.behavioral_finance_service import BehavioralFinanceService

router = APIRouter()

# 初始化服务 - 使用 AKShare 数据源
data_source = MultiDataSource()
print("Using AKShare data source for reliable financial data")
normalizer = DataNormalizer()
analyzer = MarketAnalysisService()
structure_analyzer = MarketStructureService()
behavioral_analyzer = BehavioralFinanceService()

@router.get("/")
async def health_check():
    """健康检查"""
    return {"status": "OK", "message": "Market Anomaly Analysis API is running"}

@router.get("/stock/{symbol}")
async def get_stock_data(symbol: str, days: int = 30) -> Dict[str, Any]:
    """获取股票数据"""
    try:
        # 计算日期范围
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # 获取数据
        raw_data = data_source.fetch_stock_data(symbol, start_date, end_date)
        
        # 验证数据
        if not data_source.validate_data(raw_data):
            raise HTTPException(status_code=400, detail="Invalid data received")
        
        # 标准化数据
        normalized_data = normalizer.normalize_stock_data(raw_data)
        
        # 获取股票信息
        stock_info = data_source.get_stock_info(symbol)
        
        return {
            "symbol": symbol.upper(),
            "stock_info": stock_info,
            "period": {
                "start_date": start_date.strftime('%Y-%m-%d'),
                "end_date": end_date.strftime('%Y-%m-%d'),
                "days": len(normalized_data)
            },
            "data": normalized_data.reset_index().to_dict('records')
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching stock data: {str(e)}")

@router.get("/analysis/{symbol}")
async def analyze_stock(symbol: str, days: int = 60) -> Dict[str, Any]:
    """分析股票并检测异常"""
    try:
        # 计算日期范围（分析需要更多历史数据）
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # 获取数据
        raw_data = data_source.fetch_stock_data(symbol, start_date, end_date)
        
        # 验证数据
        if not data_source.validate_data(raw_data):
            raise HTTPException(status_code=400, detail="Invalid data received")
        
        # 标准化数据
        normalized_data = normalizer.normalize_stock_data(raw_data)
        
        # 执行综合分析
        analysis_results = analyzer.comprehensive_analysis(normalized_data)
        
        # 获取股票信息
        stock_info = data_source.get_stock_info(symbol)
        
        return {
            "symbol": symbol.upper(),
            "stock_info": stock_info,
            "analysis_period": {
                "start_date": start_date.strftime('%Y-%m-%d'),
                "end_date": end_date.strftime('%Y-%m-%d'),
                "days": len(normalized_data)
            },
            "analysis_results": analysis_results
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing stock: {str(e)}")

@router.get("/indicators/{symbol}")
async def get_technical_indicators(symbol: str, days: int = 30) -> Dict[str, Any]:
    """获取技术指标"""
    try:
        # 计算日期范围
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # 获取数据
        raw_data = data_source.fetch_stock_data(symbol, start_date, end_date)
        normalized_data = normalizer.normalize_stock_data(raw_data)
        
        # 计算技术指标
        data_with_indicators = analyzer.calculate_technical_indicators(normalized_data)
        
        # 清理无效值以确保JSON兼容性
        data_clean = data_with_indicators.replace([float('inf'), float('-inf')], None)
        data_clean = data_clean.where(pd.notna(data_clean), None)
        
        # 转换为字典并处理日期
        records = data_clean.reset_index().to_dict('records')
        for record in records:
            # 确保日期字段是字符串格式
            if 'date' in record and record['date'] is not None:
                if hasattr(record['date'], 'strftime'):
                    record['date'] = record['date'].strftime('%Y-%m-%d %H:%M:%S')
                else:
                    record['date'] = str(record['date'])
        
        return {
            "symbol": symbol.upper(),
            "period": {
                "start_date": start_date.strftime('%Y-%m-%d'),
                "end_date": end_date.strftime('%Y-%m-%d')
            },
            "indicators": records
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating indicators: {str(e)}")

@router.get("/market/overview")
async def get_market_overview() -> Dict[str, Any]:
    """获取市场概览"""
    try:
        market_data = data_source.fetch_market_data()
        
        return {
            "timestamp": datetime.now().isoformat(),
            "market_data": market_data.to_dict('index') if not market_data.empty else {}
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching market overview: {str(e)}")

@router.get("/market/shareholders")
async def get_market_shareholders(date: str = None) -> Dict[str, Any]:
    """获取市场股东结构数据
    
    Args:
        date: 可选，日期字符串格式为YYYYMMDD，如20210630
    """
    try:
        # 获取股东数据
        shareholder_data = data_source.fetch_shareholder_data(date)
        
        # 分析股东结构
        analysis = structure_analyzer.analyze_shareholder_structure(shareholder_data)
        
        return {
            "timestamp": datetime.now().isoformat(),
            "query_date": date or "latest_quarter",
            "analysis": analysis
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing shareholders: {str(e)}")

@router.get("/market/dragon-tiger")
async def get_dragon_tiger_list() -> Dict[str, Any]:
    """获取龙虎榜机构席位数据"""
    try:
        # 获取龙虎榜数据
        dragon_tiger_data = data_source.fetch_dragon_tiger_list()
        
        # 分析席位数据
        analysis = structure_analyzer.analyze_dragon_tiger_list(dragon_tiger_data)
        
        return {
            "timestamp": datetime.now().isoformat(),
            "analysis": analysis,
            "raw_data_sample": dragon_tiger_data.head(5).to_dict('records') if not dragon_tiger_data.empty else []
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing dragon tiger list: {str(e)}")

@router.get("/stock/{symbol}/structure")
async def get_stock_structure(symbol: str) -> Dict[str, Any]:
    """获取个股股东结构分析
    
    Args:
        symbol: 股票代码
    """
    try:
        # 获取个股股东数据
        holder_data = data_source.fetch_individual_stock_holders(symbol)
        
        # 分析股东结构
        analysis = structure_analyzer.analyze_individual_stock_structure(symbol, holder_data)
        
        return analysis
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing stock structure: {str(e)}")

@router.get("/behavior/anchoring/{symbol}")
async def analyze_anchoring_bias(
    symbol: str, 
    days: int = 252,
    time_decay: float = 0.1
) -> Dict[str, Any]:
    """分析锚定效应
    
    Args:
        symbol: 股票代码
        days: 分析周期（天数，默认252天即1年）
        time_decay: 时间衰减因子（0.05-0.3，默认0.1）
    """
    try:
        # 参数验证
        if days < 10 or days > 1000:
            raise HTTPException(status_code=400, detail="分析周期应在10-1000天之间")
        
        if time_decay < 0.01 or time_decay > 0.5:
            raise HTTPException(status_code=400, detail="时间衰减因子应在0.01-0.5之间")
        
        # 获取数据
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days + 30)  # 多获取一些数据确保足够
        
        raw_data = data_source.fetch_stock_data(symbol, start_date, end_date)
        normalized_data = normalizer.normalize_stock_data(raw_data)
        
        # 进行锚定效应分析
        anchoring_analysis = behavioral_analyzer.analyze_anchoring_bias(
            stock_data=normalized_data,
            analysis_period=days,
            time_decay_factor=time_decay
        )
        
        return {
            "symbol": symbol.upper(),
            "analysis_type": "anchoring_bias",
            "parameters": {
                "analysis_period_days": days,
                "time_decay_factor": time_decay,
                "actual_data_points": anchoring_analysis.get('analysis_period', 0)
            },
            "result": anchoring_analysis,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing anchoring bias: {str(e)}")

@router.get("/behavior/herding/{symbol}")
async def analyze_herding_behavior(
    symbol: str, 
    days: int = 100
) -> Dict[str, Any]:
    """分析羊群效应 - 简化版
    
    Args:
        symbol: 股票代码
        days: 分析周期（天数，默认100天）
    """
    try:
        # 参数验证
        if days < 10 or days > 500:
            raise HTTPException(status_code=400, detail="分析周期应在10-500天之间")
        
        # 获取数据
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days + 20)  # 多获取一些数据确保足够
        
        raw_data = data_source.fetch_stock_data(symbol, start_date, end_date)
        normalized_data = normalizer.normalize_stock_data(raw_data)
        
        # 进行羊群效应分析
        herding_analysis = behavioral_analyzer.analyze_herding_behavior(
            stock_data=normalized_data
        )
        
        return {
            "symbol": symbol.upper(),
            "analysis_type": "herding_behavior",
            "parameters": {
                "analysis_period_days": days,
                "actual_data_points": len(normalized_data)
            },
            "result": herding_analysis,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing herding behavior: {str(e)}")

@router.get("/sources/status")
async def get_data_sources_status() -> Dict[str, Any]:
    """获取所有数据源状态"""
    try:
        source_info = data_source.get_source_info()
        source_status = data_source.get_source_status()
        
        return {
            "multi_source_info": source_info,
            "individual_sources": source_status,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error checking data sources: {str(e)}")
