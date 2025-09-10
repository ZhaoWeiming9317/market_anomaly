import pandas as pd
import numpy as np
from typing import Dict, Any, List
from datetime import datetime

class MarketStructureService:
    """市场结构分析服务 - 股东结构和席位分析"""
    
    def __init__(self):
        pass
    
    def analyze_shareholder_structure(self, shareholder_data: pd.DataFrame) -> Dict[str, Any]:
        """分析股东结构数据"""
        if shareholder_data.empty:
            return {"error": "No shareholder data available"}
        
        try:
            # 清理数据
            df = shareholder_data.copy()
            
            # 基本统计
            stats = {
                "total_stocks": len(df),
                "avg_shareholders": int(df['股东户数'].mean()) if '股东户数' in df.columns else 0,
                "median_shareholders": int(df['股东户数'].median()) if '股东户数' in df.columns else 0,
                "avg_market_value_per_holder": int(df['户均持股市值'].mean()) if '户均持股市值' in df.columns else 0
            }
            
            # 股东户数变化分析
            if '较上期变化' in df.columns:
                df_change = df['较上期变化'].dropna()
                change_stats = {
                    "increasing_count": len(df_change[df_change > 0]),
                    "decreasing_count": len(df_change[df_change < 0]),
                    "stable_count": len(df_change[df_change == 0]),
                    "avg_change_rate": float(df_change.mean())
                }
            else:
                change_stats = {}
            
            # 集中度分析
            concentration_analysis = self._analyze_concentration(df)
            
            # 异常检测
            anomalies = self._detect_shareholder_anomalies(df)
            
            return {
                "timestamp": datetime.now().isoformat(),
                "basic_stats": stats,
                "change_analysis": change_stats,
                "concentration_analysis": concentration_analysis,
                "anomalies": anomalies,
                "top_stocks_by_shareholders": self._get_top_stocks(df, '股东户数', 10),
                "top_stocks_by_avg_value": self._get_top_stocks(df, '户均持股市值', 10)
            }
            
        except Exception as e:
            return {"error": f"Analysis failed: {str(e)}"}
    
    def analyze_dragon_tiger_list(self, dragon_tiger_data: pd.DataFrame) -> Dict[str, Any]:
        """分析龙虎榜席位数据"""
        if dragon_tiger_data.empty:
            return {"error": "No dragon tiger list data available"}
        
        try:
            df = dragon_tiger_data.copy()
            
            # 基本统计
            stats = {
                "total_records": len(df),
                "unique_stocks": len(df['股票代码'].unique()) if '股票代码' in df.columns else 0,
                "total_institutional_buy": int(df['机构席位买入额'].sum()) if '机构席位买入额' in df.columns else 0,
                "total_institutional_sell": int(df['机构席位卖出额'].sum()) if '机构席位卖出额' in df.columns else 0,
            }
            
            # 净买入分析
            if '机构席位买入额' in df.columns and '机构席位卖出额' in df.columns:
                df['净买入额'] = df['机构席位买入额'] - df['机构席位卖出额']
                stats["net_institutional_flow"] = int(df['净买入额'].sum())
                
                # 最活跃股票
                most_active = df.nlargest(10, '净买入额')[['股票代码', '股票名称', '净买入额']].to_dict('records')
                least_active = df.nsmallest(10, '净买入额')[['股票代码', '股票名称', '净买入额']].to_dict('records')
            else:
                most_active = []
                least_active = []
            
            # 类型分析
            type_analysis = {}
            if '类型' in df.columns:
                type_counts = df['类型'].value_counts().to_dict()
                type_analysis = {
                    "type_distribution": type_counts,
                    "most_common_type": df['类型'].mode().iloc[0] if not df['类型'].mode().empty else "Unknown"
                }
            
            return {
                "timestamp": datetime.now().isoformat(),
                "basic_stats": stats,
                "type_analysis": type_analysis,
                "most_net_bought": most_active,
                "most_net_sold": least_active,
                "market_sentiment": self._analyze_market_sentiment(df)
            }
            
        except Exception as e:
            return {"error": f"Dragon tiger analysis failed: {str(e)}"}
    
    def analyze_individual_stock_structure(self, symbol: str, holder_data: Dict[str, Any]) -> Dict[str, Any]:
        """分析个股股东结构"""
        try:
            if 'error' in holder_data:
                return holder_data
            
            analysis = {
                "symbol": symbol,
                "timestamp": datetime.now().isoformat(),
                "shareholder_structure": {
                    "total_shareholders": holder_data.get('total_shareholders', 0),
                    "quarter_change": holder_data.get('change_from_last_quarter', 0),
                    "average_holdings_value": holder_data.get('average_holdings_value', 0),
                    "concentration_metrics": {
                        "institutional_ratio": holder_data.get('institutional_ratio', 0),
                        "retail_ratio": holder_data.get('retail_ratio', 0),
                        "top_10_ratio": holder_data.get('top_10_shareholders_ratio', 0)
                    }
                }
            }
            
            # 股东分类分析
            if 'details' in holder_data:
                details = holder_data['details']
                analysis["holder_categories"] = {
                    "large_holders": {
                        "count": details.get('large_holders', {}).get('count', 0),
                        "percentage": details.get('large_holders', {}).get('percentage', 0)
                    },
                    "medium_holders": {
                        "count": details.get('medium_holders', {}).get('count', 0),
                        "percentage": details.get('medium_holders', {}).get('percentage', 0)
                    },
                    "retail_investors": {
                        "count": details.get('retail_investors', {}).get('count', 0),
                        "percentage": details.get('retail_investors', {}).get('percentage', 0)
                    }
                }
            
            # 结构健康度评估
            analysis["structure_health"] = self._assess_structure_health(holder_data)
            
            return analysis
            
        except Exception as e:
            return {"error": f"Individual stock analysis failed: {str(e)}"}
    
    def _analyze_concentration(self, df: pd.DataFrame) -> Dict[str, Any]:
        """分析持股集中度"""
        try:
            if '户均持股市值' not in df.columns:
                return {}
            
            avg_values = df['户均持股市值'].dropna()
            
            return {
                "high_concentration_count": len(avg_values[avg_values > avg_values.quantile(0.8)]),
                "medium_concentration_count": len(avg_values[(avg_values >= avg_values.quantile(0.2)) & (avg_values <= avg_values.quantile(0.8))]),
                "low_concentration_count": len(avg_values[avg_values < avg_values.quantile(0.2)]),
                "concentration_index": float(avg_values.std() / avg_values.mean()) if avg_values.mean() > 0 else 0
            }
        except Exception:
            return {}
    
    def _detect_shareholder_anomalies(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """检测股东结构异常"""
        anomalies = []
        
        try:
            # 股东户数异常变化
            if '较上期变化' in df.columns:
                change_col = df['较上期变化'].dropna()
                threshold = change_col.std() * 2
                
                for idx, row in df.iterrows():
                    if pd.notna(row.get('较上期变化')) and abs(row['较上期变化']) > threshold:
                        anomalies.append({
                            "type": "shareholder_change_anomaly",
                            "stock_code": row.get('股票代码', 'Unknown'),
                            "stock_name": row.get('股票简称', 'Unknown'),
                            "change_rate": float(row['较上期变化']),
                            "description": f"股东户数变化异常: {row['较上期变化']:.1f}%"
                        })
            
            # 户均持股市值异常
            if '户均持股市值' in df.columns:
                value_col = df['户均持股市值'].dropna()
                high_threshold = value_col.quantile(0.95)
                
                for idx, row in df.iterrows():
                    if pd.notna(row.get('户均持股市值')) and row['户均持股市值'] > high_threshold:
                        anomalies.append({
                            "type": "high_concentration_anomaly",
                            "stock_code": row.get('股票代码', 'Unknown'),
                            "stock_name": row.get('股票简称', 'Unknown'),
                            "avg_value": int(row['户均持股市值']),
                            "description": f"户均持股市值异常高: {row['户均持股市值']:,.0f}元"
                        })
                        
        except Exception as e:
            print(f"Error detecting anomalies: {e}")
        
        return anomalies[:10]  # 限制返回数量
    
    def _get_top_stocks(self, df: pd.DataFrame, column: str, limit: int) -> List[Dict[str, Any]]:
        """获取排名前列的股票"""
        try:
            if column not in df.columns:
                return []
            
            top_df = df.nlargest(limit, column)
            result = []
            
            for idx, row in top_df.iterrows():
                result.append({
                    "stock_code": row.get('股票代码', 'Unknown'),
                    "stock_name": row.get('股票简称', 'Unknown'),
                    "value": int(row[column]) if pd.notna(row[column]) else 0,
                    "rank": len(result) + 1
                })
            
            return result
        except Exception:
            return []
    
    def _analyze_market_sentiment(self, df: pd.DataFrame) -> Dict[str, Any]:
        """分析市场情绪"""
        try:
            if '净买入额' not in df.columns:
                return {}
            
            net_flows = df['净买入额'].dropna()
            
            return {
                "bullish_count": len(net_flows[net_flows > 0]),
                "bearish_count": len(net_flows[net_flows < 0]),
                "neutral_count": len(net_flows[net_flows == 0]),
                "overall_sentiment": "bullish" if net_flows.sum() > 0 else "bearish",
                "sentiment_strength": abs(float(net_flows.sum())) / len(net_flows) if len(net_flows) > 0 else 0
            }
        except Exception:
            return {}
    
    def _assess_structure_health(self, holder_data: Dict[str, Any]) -> Dict[str, Any]:
        """评估股东结构健康度"""
        try:
            institutional_ratio = holder_data.get('institutional_ratio', 0)
            retail_ratio = holder_data.get('retail_ratio', 0)
            top_10_ratio = holder_data.get('top_10_shareholders_ratio', 0)
            
            # 健康度评分 (0-100)
            score = 0
            
            # 机构投资者比例适中加分
            if 0.3 <= institutional_ratio <= 0.7:
                score += 30
            elif 0.2 <= institutional_ratio <= 0.8:
                score += 20
            else:
                score += 10
            
            # 前10大股东集中度适中加分
            if 0.3 <= top_10_ratio <= 0.6:
                score += 25
            elif 0.2 <= top_10_ratio <= 0.7:
                score += 15
            else:
                score += 5
            
            # 散户参与度适中加分
            if 0.2 <= retail_ratio <= 0.5:
                score += 25
            elif 0.1 <= retail_ratio <= 0.6:
                score += 15
            else:
                score += 5
            
            # 股东户数变化稳定加分
            change_rate = abs(holder_data.get('change_from_last_quarter', 0))
            if change_rate <= 5:
                score += 20
            elif change_rate <= 10:
                score += 10
            else:
                score += 0
            
            # 健康度等级
            if score >= 80:
                level = "excellent"
            elif score >= 60:
                level = "good"
            elif score >= 40:
                level = "fair"
            else:
                level = "poor"
            
            return {
                "score": score,
                "level": level,
                "factors": {
                    "institutional_balance": institutional_ratio,
                    "concentration_level": top_10_ratio,
                    "retail_participation": retail_ratio,
                    "stability": change_rate
                }
            }
            
        except Exception:
            return {"score": 0, "level": "unknown", "factors": {}}
