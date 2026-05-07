import React from 'react';
import { Layout, Typography } from 'antd';
import { RobotOutlined } from '@ant-design/icons';
import Dashboard from './pages/Dashboard';

const { Header, Content } = Layout;
const { Title } = Typography;

const App: React.FC = () => {
  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Header
        style={{
          display: 'flex',
          alignItems: 'center',
          background: '#001529',
          padding: '0 24px',
        }}
      >
        <RobotOutlined style={{ fontSize: 24, color: '#1890ff', marginRight: 12 }} />
        <Title level={3} style={{ color: '#fff', margin: 0 }}>
          ACGES - 全栈代码自主生成系统
        </Title>
      </Header>
      <Content style={{ padding: '24px', background: '#f0f2f5' }}>
        <Dashboard />
      </Content>
    </Layout>
  );
};

export default App;
