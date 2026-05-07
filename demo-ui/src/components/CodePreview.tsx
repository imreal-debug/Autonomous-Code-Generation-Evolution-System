import React, { useState, useEffect } from 'react';
import { Card, Tabs, Spin, Empty } from 'antd';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { vscDarkPlus } from 'react-syntax-highlighter/dist/esm/styles/prism';
import { getTaskFiles, getTaskFile, type FileInfo } from '../services/api';

const getLanguage = (path: string): string => {
  if (path.endsWith('.py')) return 'python';
  if (path.endsWith('.tsx') || path.endsWith('.ts')) return 'typescript';
  if (path.endsWith('.jsx') || path.endsWith('.js')) return 'javascript';
  if (path.endsWith('.yaml') || path.endsWith('.yml')) return 'yaml';
  if (path.endsWith('.json')) return 'json';
  if (path.endsWith('.css')) return 'css';
  if (path.endsWith('.html')) return 'html';
  if (path.endsWith('.md')) return 'markdown';
  return 'text';
};

interface Props {
  taskId: string | null;
  fileType: string;
}

const CodePreview: React.FC<Props> = ({ taskId, fileType }) => {
  const [files, setFiles] = useState<FileInfo[]>([]);
  const [activeFile, setActiveFile] = useState<string>('');
  const [content, setContent] = useState<string>('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!taskId) return;
    getTaskFiles(taskId).then((f) => {
      const filtered = f.filter((file) => {
        if (fileType === 'backend') return file.path.startsWith('backend/');
        if (fileType === 'frontend') return file.path.startsWith('frontend/');
        if (fileType === 'config') return !file.path.startsWith('backend/') && !file.path.startsWith('frontend/');
        return true;
      });
      setFiles(filtered);
      if (filtered.length > 0) {
        setActiveFile(filtered[0].path);
      }
    });
  }, [taskId, fileType]);

  useEffect(() => {
    if (!taskId || !activeFile) return;
    setLoading(true);
    getTaskFile(taskId, activeFile)
      .then(setContent)
      .finally(() => setLoading(false));
  }, [taskId, activeFile]);

  if (!taskId) {
    return (
      <Card title="代码预览">
        <Empty description="等待任务开始" />
      </Card>
    );
  }

  return (
    <Card title="代码预览" style={{ height: '100%' }}>
      {files.length > 0 ? (
        <>
          <Tabs
            size="small"
            activeKey={activeFile}
            onChange={setActiveFile}
            items={files.slice(0, 10).map((f) => ({
              key: f.path,
              label: f.path.split('/').pop(),
            }))}
          />
          <Spin spinning={loading}>
            <SyntaxHighlighter
              language={getLanguage(activeFile)}
              style={vscDarkPlus}
              customStyle={{ maxHeight: 400, fontSize: 12, borderRadius: 4 }}
              showLineNumbers
            >
              {content || '// Loading...'}
            </SyntaxHighlighter>
          </Spin>
        </>
      ) : (
        <Empty description="暂无生成文件" />
      )}
    </Card>
  );
};

export default CodePreview;
