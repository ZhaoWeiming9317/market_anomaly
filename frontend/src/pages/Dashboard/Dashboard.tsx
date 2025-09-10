import React, { useState, useEffect } from 'react';
import { Card, Row, Col, Statistic, Spin, Alert, Input, Button, Space } from 'antd';
import { 
  ArrowUpOutlined, 
  BankOutlined, 
  SearchOutlined, 
  ReloadOutlined 
} from '@ant-design/icons';
import { systemAPI, stockAPI, behaviorAPI } from '../../services/api';
import { StockData, HerdingAnalysis } from '../../types/api';

const { Search } = Input;

const Dashboard: React.FC = () => {
  const [loading, setLoading] = useState<boolean>(false);
  const [currentStock, setCurrentStock] = useState<string>('TSLA');
  const [stockData, setStockData] = useState<StockData | null>(null);
  const [behaviorData, setBehaviorData] = useState<HerdingAnalysis | null>(null);
  const [error, setError] = useState<string | null>(null);

  const fetchData = async (symbol: string): Promise<void> => {
    try {
      setLoading(true);
      setError(null);
      
      const [stock, behavior] = await Promise.all([
        stockAPI.getStockData(symbol, 30),
        behaviorAPI.getHerdingAnalysis(symbol, { analysis_period: 30 })
      ]);
      
      setStockData(stock);
      setBehaviorData(behavior);
    } catch (err: any) {
      console.error('获取数据失败:', err);
      setError(err.detail || err.message || '数据获取失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData(currentStock);
  }, []);

  const handleSearch = (value: string): void => {
    if (value.trim()) {
      setCurrentStock(value.trim().toUpperCase());
      fetchData(value.trim().toUpperCase());
    }
  };

  return (
    <div style={{ padding: 0 }}>
      {/* 搜索区域 */}
      <Card style={{ marginBottom: 24, textAlign: 'center' }}>
        <Space size="large">
          <Search
            placeholder="输入股票代码 (如: TSLA, AAPL)"
            allowClear
            enterButton={<SearchOutlined />}
            size="large"
            style={{ width: 300 }}
            onSearch={handleSearch}
            defaultValue={currentStock}
          />
          <Button 
            type="primary"
            icon={<ReloadOutlined />} 
            onClick={() => fetchData(currentStock)}
            loading={loading}
            size="large"
          >
            刷新
          </Button>
        </Space>
      </Card>

      {error && (
        <Alert
          message="数据加载失败"
          description={error}
          type="error"
          closable
          style={{ marginBottom: 24 }}
        />
      )}

      <Spin spinning={loading} tip="加载中...">
        <Row gutter={[24, 24]}>
          <Col xs={24} md={8}>
            <Card title="📊 股票概览">
              {stockData ? (
                <Statistic
                  title={`最新价格 (${currentStock})`}
                  value={stockData.data?.close?.[stockData.data.close.length - 1]?.toFixed(2) || '--'}
                  prefix={<ArrowUpOutlined />}
                  suffix="USD"
                />
              ) : (
                <div>暂无数据</div>
              )}
            </Card>
          </Col>

          <Col xs={24} md={8}>
            <Card title="🧠 行为分析">
              {behaviorData?.result ? (
                <Statistic
                  title="羊群效应强度"
                  value={behaviorData.result.bias_level}
                  prefix={<BankOutlined />}
                />
              ) : (
                <div>暂无数据</div>
              )}
            </Card>
          </Col>

          <Col xs={24} md={8}>
            <Card title="⚡ 系统状态">
              <Statistic
                title="API状态"
                value="正常"
                valueStyle={{ color: '#52c41a' }}
              />
            </Card>
          </Col>

          <Col span={24}>
            <Card title="📈 价格走势">
              <div style={{ 
                height: 300, 
                display: 'flex', 
                alignItems: 'center', 
                justifyContent: 'center' 
              }}>
                价格图表区域
              </div>
            </Card>
          </Col>
        </Row>
      </Spin>
    </div>
  );
};

export default Dashboard;
