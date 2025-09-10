import axios from 'axios';

// 创建axios实例
const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// 请求拦截器
api.interceptors.request.use(
  (config) => {
    // 添加loading状态
    console.log('发送请求:', config.url);
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// 响应拦截器
api.interceptors.response.use(
  (response) => {
    console.log('收到响应:', response.config.url, response.status);
    return response.data;
  },
  (error) => {
    console.error('请求错误:', error.response?.status, error.message);
    
    // 统一错误处理
    if (error.response?.status === 404) {
      throw new Error('请求的资源不存在');
    } else if (error.response?.status === 500) {
      throw new Error('服务器内部错误');
    } else if (error.code === 'ECONNABORTED') {
      throw new Error('请求超时，请稍后重试');
    } else {
      throw new Error(error.response?.data?.detail || '网络错误，请检查连接');
    }
  }
);

// API方法
export const stockAPI = {
  // 获取股票基本数据
  getStockData: (symbol, days = 30) => 
    api.get(`/stock/${symbol}?days=${days}`),
  
  // 获取技术指标
  getTechnicalIndicators: (symbol, days = 30) => 
    api.get(`/indicators/${symbol}?days=${days}`),
};

export const behaviorAPI = {
  // 锚定效应分析
  getAnchoringAnalysis: (symbol, days = 252, timeDecay = 0.1) => 
    api.get(`/behavior/anchoring/${symbol}?days=${days}&time_decay=${timeDecay}`),
  
  // 羊群效应分析
  getHerdingAnalysis: (symbol, days = 100) => 
    api.get(`/behavior/herding/${symbol}?days=${days}`),
  
  // 损失厌恶分析 (如果已实现)
  getLossAversionAnalysis: (symbol, days = 100) => 
    api.get(`/behavior/loss-aversion/${symbol}?days=${days}`),
};

export const marketAPI = {
  // 股东结构分析
  getShareholdersAnalysis: () => 
    api.get('/market/shareholders'),
  
  // 龙虎榜分析
  getDragonTigerAnalysis: () => 
    api.get('/market/dragon-tiger'),
  
  // 个股结构分析
  getStockStructure: (symbol) => 
    api.get(`/stock/${symbol}/structure`),
};

export const systemAPI = {
  // 健康检查
  healthCheck: () => 
    api.get('/'),
  
  // 数据源状态
  getDataSourceStatus: () => 
    api.get('/sources/status'),
};

// 导出默认实例
export default api;

