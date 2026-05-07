import React, { useState, useEffect, useCallback } from 'react';
import { Row, Col, message, Tag, Space, Statistic, Card } from 'antd';
import { ThunderboltOutlined, ReloadOutlined } from '@ant-design/icons';
import RequirementInput from '../components/RequirementInput';
import AgentTimeline from '../components/AgentTimeline';
import CodePreview from '../components/CodePreview';
import TestResult from '../components/TestResult';
import ReportViewer from '../components/ReportViewer';
import {
  submitTask,
  getTaskStatus,
  getTaskReport,
  createSSEConnection,
  type TaskStatus,
  type TaskReport,
} from '../services/api';

const Dashboard: React.FC = () => {
  const [taskId, setTaskId] = useState<string | null>(null);
  const [taskStatus, setTaskStatus] = useState<TaskStatus | null>(null);
  const [report, setReport] = useState<TaskReport | null>(null);
  const [loading, setLoading] = useState(false);
  const [fileType, setFileType] = useState('backend');

  const handleSubmit = useCallback(async (requirement: string, options: { max_retries: number; llm_model: string }) => {
    setLoading(true);
    try {
      const result = await submitTask(requirement, {
        max_retries: options.max_retries,
        llm_model: options.llm_model,
      });
      setTaskId(result.task_id);
      setTaskStatus(null);
      setReport(null);
      message.success(`任务已提交: ${result.task_id}`);

      // Start SSE connection
      createSSEConnection(result.task_id, (data) => {
        if (data.status === 'completed' || data.status === 'failed') {
          getTaskStatus(result.task_id).then(setTaskStatus);
          getTaskReport(result.task_id).then(setReport);
        }
      });
    } catch {
      message.error('任务提交失败');
    } finally {
      setLoading(false);
    }
  }, []);

  // Poll for status updates
  useEffect(() => {
    if (!taskId) return;

    const interval = setInterval(async () => {
      try {
        const status = await getTaskStatus(taskId);
        setTaskStatus(status);

        if (status.status === 'completed' || status.status === 'failed') {
          clearInterval(interval);
          const reportData = await getTaskReport(taskId);
          setReport(reportData);
        }
      } catch {
        // ignore polling errors
      }
    }, 2000);

    return () => clearInterval(interval);
  }, [taskId]);

  const testResults = taskStatus
    ? {
        backend: report?.test_summary
          ? { total: report.test_summary.total, passed: report.test_summary.passed, failed: report.test_summary.failed, errors: [] }
          : undefined,
        frontend: undefined,
        overall_pass: report?.test_summary ? report.test_summary.failed === 0 : undefined,
      }
    : null;

  return (
    <div>
      <Row gutter={[16, 16]}>
        {/* Left Panel */}
        <Col xs={24} lg={8}>
          <Space direction="vertical" style={{ width: '100%' }} size={16}>
            <RequirementInput onSubmit={handleSubmit} loading={loading} />

            {taskId && (
              <Card size="small">
                <Space direction="vertical" style={{ width: '100%' }}>
                  <Space>
                    <Tag color="blue">任务ID: {taskId}</Tag>
                    <Tag color={taskStatus?.status === 'completed' ? 'success' : taskStatus?.status === 'running' ? 'processing' : 'default'}>
                      {taskStatus?.status || 'pending'}
                    </Tag>
                  </Space>
                  {taskStatus?.progress && (
                    <Statistic
                      title="进度"
                      value={taskStatus.progress.percentage}
                      suffix="%"
                      prefix={<ThunderboltOutlined />}
                    />
                  )}
                  {taskStatus?.retry_count !== undefined && taskStatus.retry_count > 0 && (
                    <Statistic
                      title="重试次数"
                      value={taskStatus.retry_count}
                      prefix={<ReloadOutlined />}
                    />
                  )}
                </Space>
              </Card>
            )}
          </Space>
        </Col>

        {/* Right Panel */}
        <Col xs={24} lg={16}>
          <Space direction="vertical" style={{ width: '100%' }} size={16}>
            {/* Agent Timeline */}
            <AgentTimeline
              phases={taskStatus?.phases || []}
              currentPhase={taskStatus?.current_phase || ''}
              status={taskStatus?.status || 'pending'}
            />

            {/* Code Preview */}
            <Card
              title="代码预览"
              extra={
                <Space>
                  {['backend', 'frontend', 'config'].map((type) => (
                    <Tag
                      key={type}
                      color={fileType === type ? 'blue' : 'default'}
                      style={{ cursor: 'pointer' }}
                      onClick={() => setFileType(type)}
                    >
                      {type === 'backend' ? '后端' : type === 'frontend' ? '前端' : '配置'}
                    </Tag>
                  ))}
                </Space>
              }
            >
              <CodePreview taskId={taskId} fileType={fileType} />
            </Card>

            {/* Test Results */}
            <TestResult results={testResults} />

            {/* Report */}
            <ReportViewer report={report?.report_markdown || null} taskId={taskId} />
          </Space>
        </Col>
      </Row>
    </div>
  );
};

export default Dashboard;
