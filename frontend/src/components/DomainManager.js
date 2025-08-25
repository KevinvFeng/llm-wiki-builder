import React, { useState, useEffect } from 'react';
import { Card, Select, Button, Modal, Form, Input, Tag, Space, Typography, Empty, message } from 'antd';
import { PlusOutlined, SettingOutlined, CheckCircleOutlined } from '@ant-design/icons';
import apiService from '../services/apiService';

const { Option } = Select;
const { Text } = Typography;

const DomainManager = ({ user, onDomainChange }) => {
  const [domains, setDomains] = useState([]);
  const [activeDomain, setActiveDomain] = useState(null);
  const [isModalVisible, setIsModalVisible] = useState(false);
  const [loading, setLoading] = useState(false);
  const [form] = Form.useForm();

  useEffect(() => {
    if (user) {
      fetchDomains();
    }
  }, [user]);

  const fetchDomains = async () => {
    if (!user) {
      setDomains([]);
      setActiveDomain(null);
      return;
    }
    
    try {
      const response = await apiService.getUserDomains(user.id);
      setDomains(response.domains || []);
      
      const activeResponse = await apiService.getActiveDomain(user.id);
      if (activeResponse.domain) {
        setActiveDomain(activeResponse.domain);
        onDomainChange(activeResponse.domain);
      }
    } catch (error) {
      console.error('获取领域列表失败:', error);
      setDomains([]);
    }
  };

  const handleCreateDomain = async (values) => {
    try {
      setLoading(true);
      const response = await apiService.createDomain(user.id, values.name, values.description);
      message.success('领域创建成功');
      setIsModalVisible(false);
      form.resetFields();
      await fetchDomains();
      
      if (!activeDomain && response?.id) {
        await handleSetActive(response.id);
      }
    } catch (error) {
      const errorMessage = error.response?.data?.detail || error.response?.data?.msg || '创建领域失败';
      message.error(String(errorMessage));
    } finally {
      setLoading(false);
    }
  };

  const handleSetActive = async (domainId) => {
    try {
      await apiService.setActiveDomain(user.id, domainId);
      const selectedDomain = domains.find(d => d.id === domainId);
      setActiveDomain(selectedDomain);
      onDomainChange(selectedDomain);
      message.success('已切换到该领域');
    } catch (error) {
      const errorMessage = error.response?.data?.detail || error.response?.data?.msg || '设置活跃领域失败';
      message.error(String(errorMessage));
    }
  };

  const handleDomainChange = (domainId) => {
    handleSetActive(domainId);
  };

  return (
    <Card size="small" title="知识领域管理" style={{ marginBottom: 16 }}>
      {!user ? (
        <Empty 
          description="请先登录后管理知识领域" 
          style={{ padding: '20px 0' }}
        />
      ) : (
        <Space direction="vertical" style={{ width: '100%' }}>
          <Select
            style={{ width: '100%' }}
            placeholder="选择知识领域"
            value={activeDomain?.id}
            onChange={handleDomainChange}
            loading={loading}
            notFoundContent="暂无领域，请先创建"
          >
            {(domains || []).map((domain) => (
              <Option key={domain.id} value={domain.id}>
                <Space>
                  {domain.name}
                  {domain.id === activeDomain?.id && (
                    <CheckCircleOutlined style={{ color: '#52c41a' }} />
                  )}
                </Space>
              </Option>
            ))}
          </Select>

          <Button 
            type="dashed" 
            icon={<PlusOutlined />}
            onClick={() => setIsModalVisible(true)}
            style={{ width: '100%' }}
          >
            创建新领域
          </Button>

          {activeDomain && (
            <div style={{ 
              padding: '8px', 
              backgroundColor: '#f0f5ff', 
              borderRadius: '4px',
              fontSize: '12px'
            }}>
              <Text type="secondary">
                当前领域: <Tag color="blue">{activeDomain.name}</Tag>
              </Text>
            </div>
          )}
        </Space>
      )}

      <Modal
        title="创建知识领域"
        open={isModalVisible}
        onCancel={() => setIsModalVisible(false)}
        footer={null}
      >
        <Form form={form} onFinish={handleCreateDomain} layout="vertical">
          <Form.Item
            label="领域名称"
            name="name"
            rules={[{ required: true, message: '请输入领域名称' }]}
          >
            <Input placeholder="例如：人工智能、区块链、金融投资..." />
          </Form.Item>

          <Form.Item
            label="领域描述"
            name="description"
          >
            <Input.TextArea 
              rows={3}
              placeholder="描述这个知识领域的范围和重点..."
            />
          </Form.Item>

          <Form.Item>
            <Space>
              <Button type="primary" htmlType="submit" loading={loading}>
                创建领域
              </Button>
              <Button onClick={() => setIsModalVisible(false)}>
                取消
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>
    </Card>
  );
};

export default DomainManager;