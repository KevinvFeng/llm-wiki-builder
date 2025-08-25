import React, { useState, useEffect } from 'react';
import { Select, Card, Space, Typography, Tag, Tooltip } from 'antd';
import { InfoCircleOutlined } from '@ant-design/icons';
import apiService from '../services/apiService';

const { Option } = Select;
const { Text } = Typography;

const ModelSelector = ({ onModelChange, selectedModel }) => {
  const [models, setModels] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchModels();
  }, []);

  const fetchModels = async () => {
    setLoading(true);
    try {
      const response = await apiService.getAvailableModels();
      setModels(response.models);
    } catch (error) {
      console.error('获取模型列表失败:', error);
    } finally {
      setLoading(false);
    }
  };

  const getProviderColor = (provider) => {
    const colors = {
      'deepseek': '#1677ff',
      'kimi': '#722ed1',
      'qwen': '#fa8c16',
      'openai': '#10b981'
    };
    return colors[provider] || '#666';
  };

  const getProviderName = (provider) => {
    const names = {
      'deepseek': '深度求索',
      'kimi': '月之暗面',
      'qwen': '通义千问',
      'openai': 'OpenAI'
    };
    return names[provider] || provider;
  };

  return (
    <Card size="small" title="AI模型选择" style={{ marginBottom: 16 }}>
      <Space direction="vertical" style={{ width: '100%' }}>
        <Select
          style={{ width: '100%' }}
          placeholder="选择AI模型"
          loading={loading}
          value={selectedModel}
          onChange={onModelChange}
          optionLabelProp="label"
        >
          {models.map((model) => (
            <Option 
              key={`${model.provider}-${model.type}`} 
              value={`${model.provider}-${model.type}`}
              label={`${getProviderName(model.provider)} - ${model.name}`}
            >
              <Space>
                <Tag 
                  color={getProviderColor(model.provider)}
                  style={{ margin: 0 }}
                >
                  {getProviderName(model.provider)}
                </Tag>
                <Text>{model.name}</Text>
                {model.description && (
                  <Tooltip title={model.description}>
                    <InfoCircleOutlined style={{ color: '#999' }} />
                  </Tooltip>
                )}
              </Space>
            </Option>
          ))}
        </Select>
        
        <Text type="secondary" style={{ fontSize: 12 }}>
          💡 不同模型有不同的特点和优势，可根据需求选择合适的模型
        </Text>
      </Space>
    </Card>
  );
};

export default ModelSelector;