import React from 'react';
import { Card, Table, Tag, Progress, Statistic, Row, Col } from 'antd';
import { CheckCircleOutlined, CloseCircleOutlined } from '@ant-design/icons';

interface TestResults {
  backend?: {
    total: number;
    passed: number;
    failed: number;
    errors: Array<{ test: string; error: string; file: string }>;
  };
  frontend?: {
    total: number;
    passed: number;
    failed: number;
    errors: Array<{ test: string; error: string; file: string }>;
  };
  overall_pass?: boolean;
}

interface Props {
  results: TestResults | null;
}

const TestResult: React.FC<Props> = ({ results }) => {
  if (!results) {
    return (
      <Card title="测试结果">
        <div style={{ textAlign: 'center', color: '#999', padding: 40 }}>
          等待测试执行...
        </div>
      </Card>
    );
  }

  const backend = results.backend || { total: 0, passed: 0, failed: 0, errors: [] };
  const frontend = results.frontend || { total: 0, passed: 0, failed: 0, errors: [] };
  const totalTests = backend.total + frontend.total;
  const totalPassed = backend.passed + frontend.passed;
  const passRate = totalTests > 0 ? Math.round((totalPassed / totalTests) * 100) : 0;

  const errorColumns = [
    { title: '测试', dataIndex: 'test', key: 'test', ellipsis: true },
    { title: '错误', dataIndex: 'error', key: 'error', ellipsis: true },
    { title: '文件', dataIndex: 'file', key: 'file', ellipsis: true },
  ];

  const allErrors = [
    ...backend.errors.map((e, i) => ({ ...e, key: `b-${i}`, source: '后端' })),
    ...frontend.errors.map((e, i) => ({ ...e, key: `f-${i}`, source: '前端' })),
  ];

  return (
    <Card title="测试结果">
      <Row gutter={16} style={{ marginBottom: 16 }}>
        <Col span={8}>
          <Statistic
            title="总通过率"
            value={passRate}
            suffix="%"
            valueStyle={{ color: passRate === 100 ? '#52c41a' : '#ff4d4f' }}
            prefix={passRate === 100 ? <CheckCircleOutlined /> : <CloseCircleOutlined />}
          />
        </Col>
        <Col span={8}>
          <Statistic title="后端测试" value={backend.passed} suffix={`/ ${backend.total}`} />
        </Col>
        <Col span={8}>
          <Statistic title="前端测试" value={frontend.passed} suffix={`/ ${frontend.total}`} />
        </Col>
      </Row>

      <Progress
        percent={passRate}
        status={passRate === 100 ? 'success' : 'exception'}
        style={{ marginBottom: 16 }}
      />

      {allErrors.length > 0 && (
        <Table
          columns={errorColumns}
          dataSource={allErrors}
          size="small"
          pagination={false}
          scroll={{ y: 200 }}
        />
      )}

      {results.overall_pass && (
        <Tag color="success" icon={<CheckCircleOutlined />} style={{ marginTop: 16 }}>
          所有测试通过
        </Tag>
      )}
    </Card>
  );
};

export default TestResult;
