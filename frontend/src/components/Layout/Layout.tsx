import React, { useState } from 'react';
import { Layout as AntLayout, Menu, Button, Typography, Avatar, Dropdown } from 'antd';
import { useNavigate, useLocation } from 'react-router-dom';
import {
  DashboardOutlined,
  BuildOutlined,
  BarChartOutlined,
  LineChartOutlined,
  MenuFoldOutlined,
  MenuUnfoldOutlined,
  UserOutlined,
} from '@ant-design/icons';

const { Header, Sider, Content } = AntLayout;
const { Title } = Typography;

interface LayoutProps {
  children: React.ReactNode;
}

const Layout: React.FC<LayoutProps> = ({ children }) => {
  const [collapsed, setCollapsed] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();

  const menuItems = [
    {
      key: '/',
      icon: <DashboardOutlined />,
      label: '仪表盘',
    },
    {
      key: '/behavior',
      icon: <BuildOutlined />,
      label: '行为分析',
    },
    {
      key: '/market',
      icon: <BarChartOutlined />,
      label: '市场结构',
    },
    {
      key: '/technical',
      icon: <LineChartOutlined />,
      label: '技术分析',
    },
  ];

  const handleMenuClick = ({ key }: { key: string }) => {
    navigate(key);
  };

  return (
    <AntLayout style={{ minHeight: '100vh' }}>
      <Sider
        trigger={null}
        collapsible
        collapsed={collapsed}
        style={{ 
          background: '#ffffff', 
          boxShadow: '2px 0 8px rgba(0, 0, 0, 0.1)',
          borderRight: '1px solid #d9d9d9'
        }}
      >
        <div style={{ 
          display: 'flex', 
          alignItems: 'center', 
          justifyContent: 'center',
          height: 64,
          background: '#ffffff',
          color: '#333333',
          fontWeight: 600,
          fontSize: 18,
          borderBottom: '1px solid #d9d9d9'
        }}>
          📊 {!collapsed && '行为金融分析'}
        </div>
        
        <Menu
          theme="light"
          mode="inline"
          selectedKeys={[location.pathname]}
          items={menuItems}
          onClick={handleMenuClick}
          style={{ borderRight: 'none', paddingTop: 16 }}
        />
      </Sider>
      
      <AntLayout>
        <Header style={{ 
          background: '#ffffff', 
          padding: '0 24px', 
          borderBottom: '1px solid #d9d9d9',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
            <Button
              type="text"
              icon={collapsed ? <MenuUnfoldOutlined /> : <MenuFoldOutlined />}
              onClick={() => setCollapsed(!collapsed)}
            />
            <Title level={4} style={{ 
              margin: 0, 
              color: '#333333',
              fontWeight: 600
            }}>
              {menuItems.find(item => item.key === location.pathname)?.label || '仪表盘'}
            </Title>
          </div>
          
          <Avatar icon={<UserOutlined />} />
        </Header>
        
        <Content style={{ 
          padding: 24, 
          background: '#fafafa',
          minHeight: 'calc(100vh - 64px)'
        }}>
          {children}
        </Content>
      </AntLayout>
    </AntLayout>
  );
};

export default Layout;

