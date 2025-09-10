import React from 'react';
import { Routes, Route } from 'react-router-dom';
import { ConfigProvider } from 'antd';
import zhCN from 'antd/locale/zh_CN';
import Layout from './components/Layout/Layout';
import Dashboard from './pages/Dashboard/Dashboard';
import BehaviorAnalysis from './pages/BehaviorAnalysis/BehaviorAnalysis';
import MarketStructure from './pages/MarketStructure/MarketStructure';
import TechnicalAnalysis from './pages/TechnicalAnalysis/TechnicalAnalysis';

// Ant Design 主题配置
const theme = {
  token: {
    colorPrimary: '#667eea',
    colorSuccess: '#52c41a',
    colorWarning: '#faad14',
    colorError: '#ff4d4f',
    borderRadius: 8,
    wireframe: false,
  },
  components: {
    Layout: {
      bodyBg: '#f0f2f5',
      headerBg: '#fff',
      siderBg: '#fff',
    },
  },
};

function App() {
  return (
    <ConfigProvider locale={zhCN} theme={theme}>
      <Layout>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/behavior" element={<BehaviorAnalysis />} />
          <Route path="/market" element={<MarketStructure />} />
          <Route path="/technical" element={<TechnicalAnalysis />} />
        </Routes>
      </Layout>
    </ConfigProvider>
  );
}

export default App;
