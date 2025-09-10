# 金融市场异常分析平台

这是一个用于分析金融市场异常的平台，使用可靠的开源数据提供数据分析功能。

## 功能特点

- 免费无限制的金融数据获取（基于 AKShare）
- 技术指标分析（RSI、MACD、布林带等）
- 市场异常检测（价格、成交量、模式异常）
- 完整的 RESTful API 接口
- 高性能数据处理

## 技术栈

- 后端：Python FastAPI
- 数据源：AKShare（免费开源）
- 数据分析：Pandas, NumPy, TA-Lib
- 技术指标：Ta 库

## 快速开始

1. 安装依赖：
```bash
pip install -r requirements.txt
```

2. 启动后端服务：
```bash
uvicorn app.main:app --reload
```

3. 启动前端服务：
```bash
cd frontend
npm install
npm start
```

## 项目结构

```
market_anomaly/
├── app/                        # 后端代码
│   ├── api/                   # API 路由
│   │   └── simple_endpoints.py # 主要API接口
│   ├── core/                  # 核心功能
│   │   ├── data_sources/      # 数据源
│   │   │   ├── akshare_source.py # AKShare数据源
│   │   │   ├── multi_source.py   # 数据源包装器
│   │   │   └── base.py           # 基础抽象类
│   │   └── integration/       # 数据整合
│   │       └── data_normalizer.py # 数据标准化
│   ├── models/                # 数据模型
│   │   └── stock.py          # 股票数据模型
│   ├── services/              # 业务逻辑
│   │   └── analysis_service.py # 分析服务
│   └── main.py               # 主应用
├── test_api.py               # API测试脚本
└── requirements.txt          # Python 依赖
```

## API 接口

- `GET /` - 根路径，显示API信息
- `GET /api/` - 健康检查
- `GET /api/sources/status` - 数据源状态
- `GET /api/stock/{symbol}?days=N` - 获取股票数据
- `GET /api/analysis/{symbol}?days=N` - 股票异常分析
- `GET /api/indicators/{symbol}?days=N` - 技术指标
- `GET /api/market/overview` - 市场概览