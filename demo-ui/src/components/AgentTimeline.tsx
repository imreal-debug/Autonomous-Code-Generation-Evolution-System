import React from 'react';
import { Card, Steps, Tag } from 'antd';
import {
  CheckCircleOutlined,
  LoadingOutlined,
  ClockCircleOutlined,
  CloseCircleOutlined,
} from '@ant-design/icons';
import type { PhaseInfo } from '../services/api';

const PHASE_LABELS: Record<string, string> = {
  parse_requirement: '需求解析',
  model_domain: '领域建模',
  generate_contract: '契约生成',
  generate_backend: '后端生成',
  generate_frontend: '前端生成',
  generate_config: '配置生成',
  run_tests: '测试执行',
  reflect_and_fix: '反思修复',
  generate_report: '交付报告',
};

interface Props {
  phases: PhaseInfo[];
  currentPhase: string;
  status: string;
}

const getPhaseStatus = (phase: PhaseInfo, currentPhase: string, taskStatus: string) => {
  if (phase.status === 'completed') return 'finish';
  if (phase.name === currentPhase && taskStatus === 'running') return 'process';
  if (taskStatus === 'failed' && phase.name === currentPhase) return 'error';
  return 'wait';
};

const getIcon = (status: string) => {
  switch (status) {
    case 'finish':
      return <CheckCircleOutlined style={{ color: '#52c41a' }} />;
    case 'process':
      return <LoadingOutlined style={{ color: '#1890ff' }} />;
    case 'error':
      return <CloseCircleOutlined style={{ color: '#ff4d4f' }} />;
    default:
      return <ClockCircleOutlined style={{ color: '#d9d9d9' }} />;
  }
};

const AgentTimeline: React.FC<Props> = ({ phases, currentPhase, status }) => {
  const allPhases = Object.keys(PHASE_LABELS).map((name) => {
    const existing = phases.find((p) => p.name === name);
    return existing || { name, status: 'pending', duration_ms: null };
  });

  return (
    <Card title="Agent 执行时间线" style={{ height: '100%' }}>
      <Steps
        direction="vertical"
        size="small"
        items={allPhases.map((phase) => ({
          title: PHASE_LABELS[phase.name] || phase.name,
          status: getPhaseStatus(phase, currentPhase, status),
          icon: getIcon(getPhaseStatus(phase, currentPhase, status)),
          description: (
            <span>
              {phase.status === 'completed' && phase.duration_ms && (
                <Tag color="success">{(phase.duration_ms / 1000).toFixed(1)}s</Tag>
              )}
              {phase.name === currentPhase && status === 'running' && (
                <Tag color="processing">进行中</Tag>
              )}
              {phase.status === 'pending' && (
                <Tag>等待中</Tag>
              )}
            </span>
          ),
        }))}
      />
    </Card>
  );
};

export default AgentTimeline;
