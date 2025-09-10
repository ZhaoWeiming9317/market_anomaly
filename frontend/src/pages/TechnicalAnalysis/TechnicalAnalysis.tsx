import React, { useState, useEffect } from 'react';
import { Card, Row, Col, Table, Spin, Alert, Input, Button, Space, Tag } from 'antd';
import { 
  LineChartOutlined, 
  SearchOutlined, 
  ReloadOutlined,
  ArrowUpOutlined,
  ArrowDownOutlined 
} from '@ant-design/icons';
import { stockAPI } from '../../services/api';
import { TechnicalIndicators } from '../../types/api';

const { Search } = Input;

interface IndicatorRow {
  key: string;
  name: string;
  value: number | string;
  signal: 'BUY' | 'SELL' | 'HOLD';
  description: string;
}

const TechnicalAnalysis: React.FC = () => {
  const [loading, setLoading] = useState<boolean>(false);
  const [currentStock, setCurrentStock] = useState<string>('TSLA');
  const [indicators, setIndicators] = useState<TechnicalIndicators | null>(null);
  const [error, setError] = useState<string | null>(null);

  const fetchIndicators = async (symbol: string): Promise<void> => {
    try {
      setLoading(true);
      setError(null);
      const data = await stockAPI.getTechnicalIndicators(symbol);
      setIndicators(data);
    } catch (err: any) {
      console.error('获取技术指标失败:', err);
      setError(err.detail || err.message || '技术指标获取失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchIndicators(currentStock);
  }, []);

  const handleSearch = (value: string): void => {
    if (value.trim()) {
      setCurrentStock(value.trim().toUpperCase());
      fetchIndicators(value.trim().toUpperCase());
    }
  };

  const renderTrendTag = (value: number): JSX.Element => {
    if (value > 0.02) return <Tag color="green"><ArrowUpOutlined /> 强势上涨</Tag>;
    if (value > 0) return <Tag color="lime">小幅上涨</Tag>;
    if (value > -0.02) return <Tag color="orange">小幅下跌</Tag>;
    return <Tag color="red"><ArrowDownOutlined /> 显著下跌</Tag>;
  };

  const columns = [
    {
      title: '指标名称',
      dataIndex: 'name',
      key: 'name',
      width: 120,
    },
    {
      title: '当前值',
      dataIndex: 'value',
      key: 'value',
      render: (value: number | string) => typeof value === 'number' ? value.toFixed(4) : value,
    },
    {
      title: '信号',
      dataIndex: 'signal',
      key: 'signal',
      render: (signal: 'BUY' | 'SELL' | 'HOLD') => {
        const color = signal === 'BUY' ? 'green' : signal === 'SELL' ? 'red' : 'blue';
        return <Tag color={color}>{signal}</Tag>;
      },
    },
    {
      title: '描述',
      dataIndex: 'description',
      key: 'description',
    },
  ];

  const getTableData = (): IndicatorRow[] => {
    if (!indicators?.technical_indicators) return [];
    
    const data = [];
    const tech = indicators.technical_indicators;
    
    // RSI
    if (tech.rsi !== undefined) {
      data.push({
        key: 'rsi',
        name: 'RSI',
        value: tech.rsi,
        signal: (tech.rsi > 70 ? 'SELL' : tech.rsi < 30 ? 'BUY' : 'HOLD') as 'BUY' | 'SELL' | 'HOLD',
        description: ' 相对强弱指数'
      });
    }
    
    // MACD
    if (tech.macd !== undefined) {
      data.push({
        key: 'macd',
        name: 'MACD',
        value: tech.macd,
        signal: (tech.macd > 0 ? 'BUY' : 'SELL') as 'BUY' | 'SELL' | 'HOLD',
        description: 'Moving Average Convergence Divergence'
      });
    }
    
    // Bollinger Bands
    if (tech.bb_upper && tech.bb_lower) {
      data.push({
        key: 'bb',
        name: 'Bollinger',
        value: `${tech.bb_upper.toFixed(2)} / ${tech.bb_lower.toFixed(2)}`,
        signal: 'HOLD' as 'BUY' | 'SELL' | 'HOLD',
        description: '布林带上下轨'
      });
    }
    
    return data;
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
            icon={<ReloadOutlined />} 
            onClick={() => fetchIndicators(currentStock)}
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

      <Spin spinning={loading} tip="加载技术指标...">
        <Row gutter={[24, 24]}>
          <Col span={24}>
            <Card 
              title={
                <span>
                  <LineChartOutlined style={{ marginRight: 8 }} />
                  技术指标分析 - {currentStock}
                </span>
              }
            >
              <Table
                columns={columns}
                dataSource={getTableData()}
                pagination={false}
                size="small"
              />
            </Card>
          </Col>

          {indicators?.price_trend && (
            <Col span={24}>
              <Card title="📈 价格趋势">
                <Row gutter={[16, 16]}>
                  <Col xs={24} sm={8}>
                    <Card size="small">
                      <div style={{ textAlign: 'center' }}>
                        <div>短期趋势</div>
                        {renderTrendTag(indicators.price_trend.short_term || 0)}
                      </div>
                    </Card>
                  </Col>
                  <Col xs={24} sm={8}>
                    <Card size="small">
                      <div style={{ textAlign: 'center' }}>
                        <div>中期趋势</div>
                        {renderTrendTag(indicators.price_trend.medium_term || 0)}
                      </div>
                    </Card>
                  </Col>
                  <Col xs={24} sm={8}>
                    <Card size="small">
                      <div style={{ textAlign: 'center' }}>
                        <div>长期趋势</div>
                        {renderTrendTag(indicators.price_trend.long_term || 0)}
                      </div>
                    </Card>
                  </Col>
                </Row>
              </Card>
            </Col>
          )}
        </Row>
      </Spin>
    </div>
  );
};

export default TechnicalAnalysis;
