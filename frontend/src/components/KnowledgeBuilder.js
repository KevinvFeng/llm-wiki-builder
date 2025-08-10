import React, { useState, useRef, useEffect } from 'react';
import { Card, Input, Button, Space, Typography, Spin, message, Modal, Form, Alert } from 'antd';
import { SendOutlined, PlusOutlined, LoadingOutlined } from '@ant-design/icons';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import rehypeHighlight from 'rehype-highlight';
import apiService from '../services/apiService';

const { Title, Text } = Typography;
const { TextArea } = Input;

const KnowledgeBuilder = () => {
  const [inputValue, setInputValue] = useState('');
  const [description, setDescription] = useState('');
  const [isGenerating, setIsGenerating] = useState(false);
  const [generatingTopic, setGeneratingTopic] = useState('');
  const [messages, setMessages] = useState([]);
  const [isModalVisible, setIsModalVisible] = useState(false);
  const [form] = Form.useForm();
  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleGenerate = async (topic, desc = '') => {
    if (!topic.trim()) {
      message.warning('请输入知识主题');
      return;
    }

    setIsGenerating(true);
    setGeneratingTopic(topic);
    setIsModalVisible(false);
    
    // 添加用户消息
    const userMessage = {
      id: Date.now(),
      type: 'user',
      content: topic,
      description: desc
    };
    setMessages(prev => [...prev, userMessage]);

    // 添加加载消息
    const loadingMessage = {
      id: Date.now() + 1,
      type: 'loading',
      content: `正在生成关于 "${topic}" 的知识文档...`
    };
    setMessages(prev => [...prev, loadingMessage]);

    try {
      const response = await apiService.generateKnowledge(topic, desc);
      message.success('知识文档生成任务已启动');
      
      // 移除加载消息
      setMessages(prev => prev.filter(msg => msg.id !== loadingMessage.id));
      
      // 添加成功消息
      const successMessage = {
        id: Date.now() + 2,
        type: 'success',
        content: `已启动 "${topic}" 的知识文档生成，请稍后在左侧文档列表中查看`
      };
      setMessages(prev => [...prev, successMessage]);

    } catch (error) {
      console.error('生成失败:', error);
      message.error('生成知识文档失败，请重试');
      
      // 移除加载消息
      setMessages(prev => prev.filter(msg => msg.id !== loadingMessage.id));
      
      // 添加错误消息
      const errorMessage = {
        id: Date.now() + 2,
        type: 'error',
        content: `生成 "${topic}" 的知识文档失败，请检查网络连接后重试`
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsGenerating(false);
      setGeneratingTopic('');
      setInputValue('');
      setDescription('');
    }
  };

  const handleFormSubmit = (values) => {
    handleGenerate(values.topic, values.description || '');
    form.resetFields();
  };

  const handleQuickGenerate = () => {
    if (inputValue.trim()) {
      handleGenerate(inputValue, description);
    }
  };

  const renderMessage = (message) => {
    switch (message.type) {
      case 'user':
        return (
          <div key={message.id} className="message user">
            <div className="message-content">
              <strong>主题:</strong> {message.content}
              {message.description && (
                <div style={{ marginTop: 8, fontSize: 14, opacity: 0.8 }}>
                  <strong>描述:</strong> {message.description}
                </div>
              )}
            </div>
          </div>
        );
      case 'loading':
        return (
          <div key={message.id} className="message assistant">
            <div className="message-content">
              <Spin indicator={<LoadingOutlined style={{ fontSize: 16 }} spin />} />
              <span style={{ marginLeft: 8 }}>{message.content}</span>
            </div>
          </div>
        );
      case 'success':
        return (
          <div key={message.id} className="message assistant">
            <div className="message-content" style={{ backgroundColor: '#f6ffed', border: '1px solid #b7eb8f', color: '#52c41a' }}>
              ✓ {message.content}
            </div>
          </div>
        );
      case 'error':
        return (
          <div key={message.id} className="message assistant">
            <div className="message-content" style={{ backgroundColor: '#fff2e8', border: '1px solid #ffccc7', color: '#ff4d4f' }}>
              ✗ {message.content}
            </div>
          </div>
        );
      default:
        return null;
    }
  };

  return (
    <div style={{ maxWidth: 800, margin: '0 auto', padding: '20px' }}>
      <Card style={{ marginBottom: 24 }}>
        <Title level={2} style={{ textAlign: 'center', marginBottom: 24 }}>
          构建你的领域知识体系
        </Title>
        
        <Alert
          message="使用说明"
          description="
            1. 输入你想了解的领域知识主题
            2. 可以选择添加详细描述帮助AI更好理解
            3. AI将为你生成结构化的知识文档
            4. 在左侧边栏查看和管理所有生成的文档
            5. 点击关键词可以进一步扩展相关概念
          "
          type="info"
          showIcon
          style={{ marginBottom: 24 }}
        />

        <Space direction="vertical" size="large" style={{ width: '100%' }}>
          <TextArea
            rows={2}
            placeholder="输入你想了解的领域知识主题，例如：机器学习基础、区块链技术、量子计算..."
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            disabled={isGenerating}
            onPressEnter={(e) => {
              if (!e.shiftKey) {
                e.preventDefault();
                handleQuickGenerate();
              }
            }}
          />

          <TextArea
            rows={2}
            placeholder="可选：添加详细描述，帮助AI更好地理解你的需求"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            disabled={isGenerating}
          />

          <Space>
            <Button
              type="primary"
              size="large"
              icon={<SendOutlined />}
              onClick={handleQuickGenerate}
              loading={isGenerating}
              disabled={!inputValue.trim()}
            >
              生成知识文档
            </Button>
            
            <Button
              size="large"
              icon={<PlusOutlined />}
              onClick={() => setIsModalVisible(true)}
            >
              高级选项
            </Button>
          </Space>
        </Space>
      </Card>

      {messages.length > 0 && (
        <Card title="生成记录" style={{ marginTop: 24 }}>
          <div style={{ maxHeight: 400, overflowY: 'auto' }}>
            {messages.map(renderMessage)}
            <div ref={messagesEndRef} />
          </div>
        </Card>
      )}

      <Modal
        title="创建知识文档"
        open={isModalVisible}
        onCancel={() => setIsModalVisible(false)}
        footer={null}
        width={600}
      >
        <Form form={form} onFinish={handleFormSubmit} layout="vertical">
          <Form.Item
            label="知识主题"
            name="topic"
            rules={[{ required: true, message: '请输入知识主题' }]}
          >
            <Input.TextArea
              rows={2}
              placeholder="例如：机器学习基础、区块链技术、量子计算..."
            />
          </Form.Item>

          <Form.Item
            label="详细描述"
            name="description"
            help="可选：提供更多信息帮助AI生成更准确的内容"
          >
            <Input.TextArea
              rows={4}
              placeholder="描述你对这个主题的理解、想了解的方面、背景知识等..."
            />
          </Form.Item>

          <Form.Item>
            <Space>
              <Button type="primary" htmlType="submit" loading={isGenerating}>
                开始生成
              </Button>
              <Button onClick={() => setIsModalVisible(false)}>
                取消
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default KnowledgeBuilder;