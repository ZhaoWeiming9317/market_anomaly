import React, { useState, useEffect } from 'react';
import { Card, Row, Col, Spin, Alert, Input, Button, Space, Statistic, Progress, Descriptions } from 'antd';
import { 
  BankOutlined, 
  SearchOutlined, 
  ReloadOutlined,
  AimOutlined,
  TeamOutlined
} from '@ant-design/icons';
import { behaviorAPI } from '../../services/api';
import { AnchoringAnalysis, HerdingAnalysis } from '../../types/api';

const { Search } = Input;

const BehaviorAnalysis: React.FC = () => {
  const [loading, setLoading] = useState<boolean>(false);
  const [currentStock, setCurrentStock] = useState<string>('TSLA');
  const [anchoringData, setAnchoringData] = useState<AnchoringAnalysis | null>(null);
  const [herdingData, setHerdingData] = useState<HerdingAnalysis | null>(null);
  const [error, setError] = useState<string | null>(null);

  const fetchBehaviorData = async (symbol: string): Promise<void> => {
    try {
      setLoading(true);
      setError(null);
      
      const [anchoring, herding] = await Promise.all([
        behaviorAPI.getAnchoringAnalysis(symbol),
        behaviorAPI.getHerdingAnalysis(symbol)
      ]);
      
      setAnchoringData(anchoring);
      setHerdingData(herding);
    } catch (err: any) {
      console.error('获取行为分析失败:', err);
      setError(err.detail || err.message || '行为分析获取失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchBehaviorData(currentStock);
  }, []);

  const handleSearch = (value: string): void => {
    if (value.trim()) {
      setCurrentStock(value.trim().toUpperCase());
      fetchBehaviorData(value.trim().toUpperCase());
    }
  };

  const getAnchorStrengthColor = (strength: number): string => {
    if (strength >= 0.7) return '#ff4d4f';
    if (strength >= 0.4) return '#faad14';
    return '#52c41a';
  };

  const getHerdingLevelColor = (level: string): string => {
    if (level === 'HIGH') return '#ff4d4f';
    if (level === 'MEDIUM') return '#faad14';
    return '#52c41a';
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
            onClick={() => fetchBehaviorData(currentStock)}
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

      <Spin spinning={loading} tip="分析行为金融数据...">
        <Row gutter={[24, 24]}>
          {/* 锚定偏差分析 */}
          <Col xs={24} lg={12}>
            <Card 
              title={
                <span>
                  <AimOutlined style={{ marginRight: 8 }} />
                  锚定偏差分析 - {currentStock}
                </span>
              }
            >
              {anchoringData?.result?.anchor_analysis ? (
                <div>
                  <Row gutter={[16, 16]}>
                    <Col span={12}>
                      <Statistic
                        title="历史最高价"
                        value={anchoringData.result.anchor_analysis.historical_high?.price || '--'}
                        precision={2}
                        prefix="$"
                      />
                    </Col>
                    <Col span={12}>
                      <Statistic
                        title="距离天数"
                        value={anchoringData.result.anchor_analysis.historical_high?.days_ago || '--'}
                        suffix="天"
                      />
                    </Col>
                  </Row>
                  
                  <div style={{ marginTop: 16 }}>
                    <div style={{ marginBottom: 8 }}>锚定强度</div>
                    <Progress
                      percent={(anchoringData.result.anchor_analysis.anchor_metrics?.anchor_strength || 0) * 100}
                      strokeColor={getAnchorStrengthColor(anchoringData.result.anchor_analysis.anchor_metrics?.anchor_strength || 0)}
                      showInfo={true}
                        format={(percent?: number) => `${((percent || 0) / 100).toFixed(2)}`}
                    />
                  </div>

                  <Descriptions 
                    size="small" 
                    column={1} 
                    style={{ marginTop: 16 }}
                    bordered
                  >
                    <Descriptions.Item label="当前价格">
                      ${anchoringData.result.anchor_analysis.current_status?.price || '--'}
                    </Descriptions.Item>
                    <Descriptions.Item label="价格比率">
                      {((anchoringData.result.anchor_analysis.current_status?.price_ratio || 0) * 100).toFixed(2)}%
                    </Descriptions.Item>
                    <Descriptions.Item label="锚定状态">
                      {anchoringData.result.anchor_analysis.anchor_metrics?.status || '--'}
                    </Descriptions.Item>
                  </Descriptions>

                  {anchoringData.result.anchor_analysis.interpretation && (
                    <Alert
                      message="分析解读"
                      description={anchoringData.result.anchor_analysis.interpretation}
                      type="info"
                      style={{ marginTop: 16 }}
                    />
                  )}
                </div>
              ) : (
                <div style={{ textAlign: 'center', padding: 40 }}>
                  <BankOutlined style={{ fontSize: 48, color: '#d9d9d9' }} />
                  <div style={{ marginTop: 16 }}>暂无锚定偏差数据</div>
                </div>
              )}
            </Card>
          </Col>

          {/* 羊群行为分析 */}
          <Col xs={24} lg={12}>
            <Card 
              title={
                <span>
                  <TeamOutlined style={{ marginRight: 8 }} />
                  羊群行为分析 - {currentStock}
                </span>
              }
            >
              {herdingData?.result ? (
                <div>
                  <Row gutter={[16, 16]}>
                    <Col span={12}>
                      <Statistic
                        title="羊群效应等级"
                        value={herdingData.result.bias_level || '--'}
                        valueStyle={{ 
                          color: getHerdingLevelColor(herdingData.result.bias_level)
                        }}
                      />
                    </Col>
                    <Col span={12}>
                      <Statistic
                        title="协同度分数"
                        value={herdingData.result.herding_metrics?.price_volume_synergy?.toFixed(3) || '--'}
                      />
                    </Col>
                  </Row>

                  <div style={{ marginTop: 16 }}>
                    <div style={{ marginBottom: 8 }}>羊群强度</div>
                    <Progress
                      percent={(herdingData.result.bias_score || 0) * 100}
                      strokeColor={getHerdingLevelColor(herdingData.result.bias_level)}
                      showInfo={true}
                        format={(percent?: number) => `${((percent || 0) / 100).toFixed(2)}`}
                    />
                  </div>

                  <Descriptions 
                    size="small" 
                    column={1} 
                    style={{ marginTop: 16 }}
                    bordered
                  >
                    <Descriptions.Item label="价量关系">
                      {herdingData.result.herding_metrics?.price_volume_relationship || '--'}
                    </Descriptions.Item>
                    <Descriptions.Item label="趋势一致性">
                      {herdingData.result.herding_metrics?.trend_consistency || '--'}
                    </Descriptions.Item>
                    <Descriptions.Item label="置信度">
                      {((herdingData.result.confidence || 0) * 100).toFixed(1)}%
                    </Descriptions.Item>
                  </Descriptions>

                  {herdingData.result.description && (
                    <Alert
                      message="行为特征"
                      description={herdingData.result.description}
                      type="info"
                      style={{ marginTop: 16 }}
                    />
                  )}

                  {herdingData.result.recommendations && herdingData.result.recommendations.length > 0 && (
                    <Alert
                      message="投资建议"
                      description={
                        <ul style={{ margin: 0, paddingLeft: 16 }}>
                          {herdingData.result.recommendations.map((rec: string, index: number) => (
                            <li key={index}>{rec}</li>
                          ))}
                        </ul>
                      }
                      type="warning"
                      style={{ marginTop: 16 }}
                    />
                  )}
                </div>
              ) : (
                <div style={{ textAlign: 'center', padding: 40 }}>
                  <TeamOutlined style={{ fontSize: 48, color: '#d9d9d9' }} />
                  <div style={{ marginTop: 16 }}>暂无羊群行为数据</div>
                </div>
              )}
            </Card>
          </Col>
        </Row>
      </Spin>
    </div>
  );
};

export default BehaviorAnalysis;
