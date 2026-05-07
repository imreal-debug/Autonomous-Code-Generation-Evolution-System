import React from 'react';
import { Card, Input, Button, Select, Space, Form } from 'antd';
import { SendOutlined } from '@ant-design/icons';

const { TextArea } = Input;

const PRESET_REQUIREMENTS = [
  '请帮我创建一个任务管理系统，支持JWT认证、任务CRUD、标签管理、筛选和统计仪表盘。前端使用React+Ant Design，后端使用FastAPI+SQLAlchemy。',
  '请帮我创建一个博客系统，支持用户注册登录、文章发布编辑、评论功能、分类标签。前端使用React+Ant Design，后端使用FastAPI+SQLAlchemy。',
  '请帮我创建一个在线商城，支持用户管理、商品管理、购物车、订单管理。前端使用React+Ant Design，后端使用FastAPI+SQLAlchemy。',
];

interface Props {
  onSubmit: (requirement: string, options: { max_retries: number; llm_model: string }) => void;
  loading: boolean;
}

const RequirementInput: React.FC<Props> = ({ onSubmit, loading }) => {
  const [form] = Form.useForm();

  const handleSubmit = () => {
    const values = form.getFieldsValue();
    onSubmit(values.requirement, {
      max_retries: values.max_retries || 3,
      llm_model: values.llm_model || 'gpt-4o',
    });
  };

  const handlePreset = (value: string) => {
    form.setFieldsValue({ requirement: value });
  };

  return (
    <Card title="需求输入" style={{ height: '100%' }}>
      <Form form={form} layout="vertical" initialValues={{
        max_retries: 3,
        llm_model: 'gpt-4o',
        requirement: PRESET_REQUIREMENTS[0],
      }}>
        <Form.Item label="预设模板">
          <Select
            placeholder="选择预设需求"
            onChange={handlePreset}
            options={PRESET_REQUIREMENTS.map((r, i) => ({
              label: `模板 ${i + 1}`,
              value: r,
            }))}
          />
        </Form.Item>

        <Form.Item name="requirement" label="需求描述" rules={[{ required: true }]}>
          <TextArea
            rows={8}
            placeholder="输入自然语言需求描述..."
            style={{ fontFamily: 'monospace' }}
          />
        </Form.Item>

        <Space style={{ width: '100%', justifyContent: 'space-between' }}>
          <Space>
            <Form.Item name="max_retries" label="最大重试" style={{ marginBottom: 0 }}>
              <Select
                style={{ width: 80 }}
                options={[0, 1, 2, 3, 5].map(n => ({ label: n, value: n }))}
              />
            </Form.Item>
            <Form.Item name="llm_model" label="模型" style={{ marginBottom: 0 }}>
              <Select
                style={{ width: 140 }}
                options={[
                  { label: 'GPT-4o', value: 'gpt-4o' },
                  { label: 'Claude Sonnet', value: 'claude-sonnet-4-20250514' },
                ]}
              />
            </Form.Item>
          </Space>
          <Button
            type="primary"
            icon={<SendOutlined />}
            onClick={handleSubmit}
            loading={loading}
            size="large"
          >
            开始生成
          </Button>
        </Space>
      </Form>
    </Card>
  );
};

export default RequirementInput;
