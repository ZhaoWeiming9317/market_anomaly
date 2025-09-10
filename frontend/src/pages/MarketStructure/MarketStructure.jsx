import React, { useState, useEffect } from 'react';
import { Card, Row, Col, Table, Spin, Alert, Input, Button, Space, Statistic, Tag } from 'antd';
import { 
  BankOutlined, 
  SearchOutlined, 
  ReloadOutlined,
  UsergroupAddOutlined,
  TrophyOutlined
} from '@ant-design/icons';
import { marketAPI } from '../../services/api';

const { Search } = Input;

const MarketStructure = () => {
  const [loading, setLoading] = useState(false);
  const [currentStock, setCurrentStock] = useState('TSLA');
  const [structureData, setStructureData] = useState(null);
  const [shareholderData, setShareholderData] = useState(null);
  const [dragonTigerData, setDragonTigerData] = useState(null);
  const [error, setError] = useState(null);

  const fetchMarketData = async (symbol) => {
    try {
      setLoading(true);
      setError(null);
      
      const [structure, shareholders, dragonTiger] = await Promise.all([
        marketAPI.getStockStructure(symbol).catch(() => null),
        marketAPI.getShareholderData().catch(() => null),
        marketAPI.getDragonTigerList().catch(() => null)
      ]);
      
      setStructureData(structure);
      setShareholderData(shareholders);
      setDragonTigerData(dragonTiger);
    } catch (err) {
      console.error('获取市场结构失败:', err);
      setError(err.message || '市场结构获取失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMarketData(currentStock);
  }, []);

  const handleSearch = (value) => {
    if (value.trim()) {
      setCurrentStock(value.trim().toUpperCase());
      fetchMarketData(value.trim().toUpperCase());
    }
  };

  const shareholderColumns = [
    {
      title: '股票代码',
      dataIndex: 'symbol',
      key: 'symbol',
      render: (text) => <Tag color="blue">{text}</Tag>
    },
    {
      title: '股东户数',
      dataIndex: 'shareholder_count',
      key: 'shareholder_count',
      render: (count) => count ? count.toLocaleString() : '--'
    },
    {
      title: '变化率',
      dataIndex: 'change_rate',
      key: 'change_rate',
      render: (rate) => {
        if (!rate) return '--';
        const color = rate > 0 ? 'green' : 'red';
        return <span style={{ color }}>{rate > 0 ? '+' : ''}{(rate * 100).toFixed(2)}%</span>;
      }
    },
    {
      title: '户均持股',
      dataIndex: 'avg_holding',
      key: 'avg_holding',
      render: (holding) => holding ? `${holding.toLocaleString()}股` : '--'
    }
  ];

  const dragonTigerColumns = [
    {
      title: '股票代码',
      dataIndex: 'symbol',
      key: 'symbol',
      render: (text) => <Tag color="blue">{text}</Tag>
    },
    {
      title: '席位名称',
      dataIndex: 'seat_name',
      key: 'seat_name',
      ellipsis: true
    },
    {
      title: '买入金额',
      dataIndex: 'buy_amount',
      key: 'buy_amount',
      render: (amount) => amount ? `¥${(amount / 10000).toFixed(2)}万` : '--'
    },
    {
      title: '卖出金额',
      dataIndex: 'sell_amount',
      key: 'sell_amount',
      render: (amount) => amount ? `¥${(amount / 10000).toFixed(2)}万` : '--'
    },
    {
      title: '净买入',
      dataIndex: 'net_amount',
      key: 'net_amount',
      render: (net) => {
        if (!net) return '--';
        const color = net > 0 ? 'green' : 'red';
        return <span style={{ color }}>¥{(net / 10000).toFixed(2)}万</span>;
      }
    }
  ];

  return (
    <div style={{ padding: 0 }}>
      {/* 搜索区域 */}
      <Card style={{ marginBottom: 24, textAlign: 'center' }}>
        <Space size="large">
          <Search
            placeholder="输入股票代码 (如: TSLA, 000001)"
            allowClear
            enterButton={<SearchOutlined />}
            size="large"
            style={{ width: 300 }}
            onSearch={handleSearch}
            defaultValue={currentStock}
          />
          <Button 
            icon={<ReloadOutlined />} 
            onClick={() => fetchMarketData(currentStock)}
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

      <Spin spinning={loading} tip="加载市场结构数据...">
        <Row gutter={[24, 24]}>
          {/* 个股结构分析 */}
          <Col span={24}>
            <Card 
              title={
                <span>
                  <BankOutlined style={{ marginRight: 8 }} />
                  个股结构分析 - {currentStock}
                </span>
              }
            >
              {structureData ? (
                <Row gutter={[16, 16]}>
                  <Col xs={24} sm={8}>
                    <Statistic
                      title="分析状态"
                      value={structureData.status || '正常'}
                      valueStyle={{ color: '#52c41a' }}
                    />
                  </Col>
                  <Col xs={24} sm={8}>
                    <Statistic
                      title="数据来源"
                      value={structureData.data_source || 'AKShare'}
                    />
                  </Col>
                  <Col xs={24} sm={8}>
                    <Statistic
                      title="更新时间"
                      value={structureData.timestamp ? new Date(structureData.timestamp).toLocaleString() : '--'}
                    />
                  </Col>
                </Row>
              ) : (
                <div style={{ textAlign: 'center', padding: 40 }}>
                  <BankOutlined style={{ fontSize: 48, color: '#d9d9d9' }} />
                  <div style={{ marginTop: 16 }}>暂无个股结构数据</div>
                </div>
              )}
            </Card>
          </Col>

          {/* 股东户数分析 */}
          <Col xs={24} lg={12}>
            <Card 
              title={
                <span>
                  <UsergroupAddOutlined style={{ marginRight: 8 }} />
                  股东户数分析
                </span>
              }
            >
              {shareholderData?.data && shareholderData.data.length > 0 ? (
                <Table
                  columns={shareholderColumns}
                  dataSource={shareholderData.data.slice(0, 10)}
                  pagination={false}
                  size="small"
                  scroll={{ x: true }}
                />
              ) : (
                <div style={{ textAlign: 'center', padding: 40 }}>
                  <UsergroupAddOutlined style={{ fontSize: 48, color: '#d9d9d9' }} />
                  <div style={{ marginTop: 16 }}>暂无股东户数数据</div>
                </div>
              )}
            </Card>
          </Col>

          {/* 龙虎榜数据 */}
          <Col xs={24} lg={12}>
            <Card 
              title={
                <span>
                  <TrophyOutlined style={{ marginRight: 8 }} />
                  龙虎榜数据
                </span>
              }
            >
              {dragonTigerData?.data && dragonTigerData.data.length > 0 ? (
                <Table
                  columns={dragonTigerColumns}
                  dataSource={dragonTigerData.data.slice(0, 10)}
                  pagination={false}
                  size="small"
                  scroll={{ x: true }}
                />
              ) : (
                <div style={{ textAlign: 'center', padding: 40 }}>
                  <TrophyOutlined style={{ fontSize: 48, color: '#d9d9d9' }} />
                  <div style={{ marginTop: 16 }}>暂无龙虎榜数据</div>
                </div>
              )}
            </Card>
          </Col>
        </Row>
      </Spin>
    </div>
  );
};

export default MarketStructure;
