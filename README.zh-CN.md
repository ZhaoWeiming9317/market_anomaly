# 金融市场异常分析平台

[English](./README.md) | 简体中文

这是一个用于分析金融市场异常的全栈平台，使用可靠的开源数据提供技术指标计算与异常检测功能。

## 功能特点

- 免费无限制的金融数据获取（基于 AKShare）
- 技术指标分析（RSI、MACD、布林带等）
- 市场异常检测（价格、成交量、模式异常）
- 完整的 RESTful API 接口
- 分层清晰的数据获取、标准化与分析架构

## 技术栈

- 后端：Python FastAPI
- 数据源：AKShare（免费开源）
- 数据分析：Pandas, NumPy, TA-Lib / `ta`
- 前端：`frontend/` Web 界面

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

## API 接口

- `GET /` - 根路径，显示 API 信息
- `GET /api/` - 健康检查
- `GET /api/sources/status` - 数据源状态
- `GET /api/stock/{symbol}?days=N` - 获取股票数据
- `GET /api/analysis/{symbol}?days=N` - 股票异常分析
- `GET /api/indicators/{symbol}?days=N` - 技术指标
- `GET /api/market/overview` - 市场概览
