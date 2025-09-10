// API响应类型定义

export interface StockData {
  symbol: string;
  data: {
    date: string[];
    open: number[];
    high: number[];
    low: number[];
    close: number[];
    volume: number[];
    adj_close: number[];
  };
  timestamp: string;
}

export interface TechnicalIndicators {
  symbol: string;
  technical_indicators: {
    rsi?: number;
    macd?: number;
    bb_upper?: number;
    bb_lower?: number;
    sma_20?: number;
    ema_12?: number;
    ema_26?: number;
    [key: string]: number | undefined;
  };
  price_trend?: {
    short_term?: number;
    medium_term?: number;
    long_term?: number;
  };
  anomalies?: Array<{
    type: string;
    severity: string;
    description: string;
    date: string;
  }>;
  timestamp: string;
}

export interface AnchoringAnalysis {
  result: {
    analyzer: string;
    analysis_period: number;
    anchor_analysis: {
      historical_high: {
        price: number;
        date: string;
        days_ago: number;
      };
      current_status: {
        price: number;
        price_ratio: number;
        gap_percent: number;
      };
      anchor_metrics: {
        time_decay: number;
        anchor_strength: number;
        status: string;
      };
      interpretation: string;
    };
    summary: string;
    timestamp: string;
    parameters: {
      analysis_period: number;
      time_decay_factor: number;
    };
  };
}

export interface HerdingAnalysis {
  result: {
    analyzer: string;
    bias_level: 'LOW' | 'MEDIUM' | 'HIGH';
    bias_score: number;
    confidence: number;
    herding_metrics: {
      price_volume_synergy: number;
      price_volume_relationship: string;
      trend_consistency: string;
    };
    description: string;
    recommendations: string[];
    timestamp: string;
  };
}

export interface ShareholderData {
  status: string;
  data: Array<{
    symbol: string;
    shareholder_count: number;
    change_rate: number;
    avg_holding: number;
    report_date: string;
  }>;
  timestamp: string;
}

export interface DragonTigerData {
  status: string;
  data: Array<{
    symbol: string;
    seat_name: string;
    buy_amount: number;
    sell_amount: number;
    net_amount: number;
    trade_date: string;
  }>;
  timestamp: string;
}

export interface StockStructure {
  status: string;
  data_source: string;
  timestamp: string;
  analysis?: {
    [key: string]: any;
  };
}

export interface SystemStatus {
  status: string;
  version: string;
  endpoints: string[];
  timestamp: string;
}

// API请求参数类型
export interface StockDataParams {
  symbol: string;
  period?: number;
}

export interface BehaviorAnalysisParams {
  symbol: string;
  analysis_period?: number;
  time_decay_factor?: number;
}

// API错误类型
export interface APIError {
  detail: string;
  status_code?: number;
}
