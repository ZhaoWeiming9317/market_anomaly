import axios, { AxiosResponse } from 'axios';
import {
  StockData,
  TechnicalIndicators,
  AnchoringAnalysis,
  HerdingAnalysis,
  ShareholderData,
  DragonTigerData,
  StockStructure,
  SystemStatus,
  StockDataParams,
  BehaviorAnalysisParams,
  APIError
} from '../types/api';

// API基础配置
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// 响应拦截器处理错误
apiClient.interceptors.response.use(
  (response: AxiosResponse) => response,
  (error) => {
    const apiError: APIError = {
      detail: error.response?.data?.detail || error.message || '网络请求失败',
      status_code: error.response?.status,
    };
    return Promise.reject(apiError);
  }
);

// 系统API
export const systemAPI = {
  getStatus: (): Promise<SystemStatus> =>
    apiClient.get<SystemStatus>('/').then(res => res.data),
  
  healthCheck: (): Promise<{ status: string }> =>
    apiClient.get<{ status: string }>('/health').then(res => res.data),
};

// 股票数据API
export const stockAPI = {
  getStockData: (symbol: string, period: number = 30): Promise<StockData> =>
    apiClient.get<StockData>(`/api/stock/${symbol}`, {
      params: { period }
    }).then(res => res.data),

  getTechnicalIndicators: (symbol: string, period: number = 60): Promise<TechnicalIndicators> =>
    apiClient.get<TechnicalIndicators>(`/api/indicators/${symbol}`, {
      params: { period }
    }).then(res => res.data),
};

// 行为金融API
export const behaviorAPI = {
  getAnchoringAnalysis: (
    symbol: string, 
    params: Partial<BehaviorAnalysisParams> = {}
  ): Promise<AnchoringAnalysis> =>
    apiClient.get<AnchoringAnalysis>(`/api/behavior/anchoring/${symbol}`, {
      params: {
        analysis_period: params.analysis_period || 252,
        time_decay_factor: params.time_decay_factor || 0.1,
      }
    }).then(res => res.data),

  getHerdingAnalysis: (
    symbol: string, 
    params: Partial<BehaviorAnalysisParams> = {}
  ): Promise<HerdingAnalysis> =>
    apiClient.get<HerdingAnalysis>(`/api/behavior/herding/${symbol}`, {
      params: {
        analysis_period: params.analysis_period || 252,
      }
    }).then(res => res.data),
};

// 市场结构API
export const marketAPI = {
  getShareholderData: (): Promise<ShareholderData> =>
    apiClient.get<ShareholderData>('/api/market/shareholders').then(res => res.data),

  getDragonTigerList: (): Promise<DragonTigerData> =>
    apiClient.get<DragonTigerData>('/api/market/dragon-tiger').then(res => res.data),

  getStockStructure: (symbol: string): Promise<StockStructure> =>
    apiClient.get<StockStructure>(`/api/stock/${symbol}/structure`).then(res => res.data),
};

// 统一导出
export default {
  system: systemAPI,
  stock: stockAPI,
  behavior: behaviorAPI,
  market: marketAPI,
};
