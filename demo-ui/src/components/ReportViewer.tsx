import React from 'react';
import { Card, Button, Space, Empty, message } from 'antd';
import { DownloadOutlined, CopyOutlined, FileTextOutlined } from '@ant-design/icons';
import ReactMarkdown from 'react-markdown';

interface Props {
  report: string | null;
  taskId: string | null;
}

const ReportViewer: React.FC<Props> = ({ report, taskId }) => {
  const handleCopy = () => {
    if (report) {
      navigator.clipboard.writeText(report);
      message.success('报告已复制到剪贴板');
    }
  };

  const handleDownload = () => {
    if (!report || !taskId) return;
    const blob = new Blob([report], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${taskId}_report.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  if (!report) {
    return (
      <Card title="交付报告">
        <Empty description="等待报告生成..." />
      </Card>
    );
  }

  return (
    <Card
      title={
        <Space>
          <FileTextOutlined />
          交付报告
        </Space>
      }
      extra={
        <Space>
          <Button icon={<CopyOutlined />} onClick={handleCopy}>
            复制
          </Button>
          <Button icon={<DownloadOutlined />} onClick={handleDownload} type="primary">
            下载
          </Button>
        </Space>
      }
      style={{ height: '100%' }}
    >
      <div style={{ maxHeight: 500, overflow: 'auto', padding: '0 8px' }}>
        <ReactMarkdown>{report}</ReactMarkdown>
      </div>
    </Card>
  );
};

export default ReportViewer;
