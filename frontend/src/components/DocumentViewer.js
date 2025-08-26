import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Card, Typography, Spin, Button, Space, Tag, message, Modal, Form } from 'antd';
import { EditOutlined, ExpandOutlined, ArrowLeftOutlined, SaveOutlined } from '@ant-design/icons';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import rehypeHighlight from 'rehype-highlight';
import apiService from '../services/apiService';

const { Title, Text } = Typography;
const { TextArea } = Form.Item;

const DocumentViewer = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [document, setDocument] = useState(null);
  const [loading, setLoading] = useState(true);
  const [keywords, setKeywords] = useState([]);
  const [isEditing, setIsEditing] = useState(false);
  const [editForm] = Form.useForm();
  const [isExpanding, setIsExpanding] = useState(false);
  const [expandKeyword, setExpandKeyword] = useState('');
  const [selectedText, setSelectedText] = useState('');
  const [showSelectionMenu, setShowSelectionMenu] = useState(false);
  const [selectionPosition, setSelectionPosition] = useState({ x: 0, y: 0 });

  useEffect(() => {
    fetchDocument();
  }, [id]);

  const fetchDocument = async () => {
    try {
      setLoading(true);
      const doc = await apiService.getDocument(id);
      setDocument(doc);
      setKeywords(doc.keywords ? JSON.parse(doc.keywords) : []);
      
      // 设置编辑表单的初始值
      editForm.setFieldsValue({
        title: doc.title,
        content: doc.content
      });
    } catch (error) {
      console.error('获取文档失败:', error);
      message.error('获取文档失败');
    } finally {
      setLoading(false);
    }
  };

  const handleEdit = () => {
    setIsEditing(true);
  };

  const handleSave = async (values) => {
    try {
      await apiService.updateDocument(id, values.content, values.title);
      message.success('文档更新成功');
      setIsEditing(false);
      fetchDocument();
    } catch (error) {
      console.error('更新失败:', error);
      message.error('更新失败');
    }
  };

  const handleExpand = async (keyword) => {
    if (!keyword.trim()) return;
    
    try {
      setIsExpanding(true);
      await apiService.expandDocument(id, keyword);
      message.success(`正在扩展 "${keyword}" 的相关内容`);
      setExpandKeyword('');
      // 刷新文档列表以显示新扩展的文档
      setTimeout(() => {
        window.location.href = '/';
      }, 1000);
    } catch (error) {
      console.error('扩展失败:', error);
      message.error('扩展失败');
    } finally {
      setIsExpanding(false);
    }
  };

  const extractBoldKeywords = (content) => {
    if (!content) return [];
    const boldRegex = /\*\*([^*]+)\*\*/g;
    const matches = [];
    let match;
    while ((match = boldRegex.exec(content)) !== null) {
      matches.push(match[1]);
    }
    return [...new Set(matches)];
  };

  const handleTextSelection = () => {
    const selection = window.getSelection();
    const text = selection.toString().trim();
    
    if (text && text.length > 0) {
      setSelectedText(text);
      
      // 获取选中文本的位置
      const range = selection.getRangeAt(0);
      const rect = range.getBoundingClientRect();
      
      setSelectionPosition({
        x: rect.left + rect.width / 2,
        y: rect.bottom + window.scrollY
      });
      setShowSelectionMenu(true);
    } else {
      setShowSelectionMenu(false);
      setSelectedText('');
    }
  };

  const handleSelectionExpand = async () => {
    if (!selectedText.trim()) return;
    
    try {
      setIsExpanding(true);
      setShowSelectionMenu(false);
      await apiService.expandDocument(id, selectedText);
      message.success(`正在扩展 "${selectedText}" 的相关内容`);
      setSelectedText('');
      // 刷新文档列表
      setTimeout(() => {
        window.location.href = '/';
      }, 1000);
    } catch (error) {
      console.error('扩展失败:', error);
      message.error('扩展失败');
    } finally {
      setIsExpanding(false);
    }
  };

  const closeSelectionMenu = () => {
    setShowSelectionMenu(false);
    setSelectedText('');
  };

  const renderDocumentContent = () => {
    if (!document) return null;

    if (isEditing) {
      return (
        <Form
          form={editForm}
          layout="vertical"
          onFinish={handleSave}
          initialValues={{
            title: document.title,
            content: document.content
          }}
        >
          <Form.Item
            label="标题"
            name="title"
            rules={[{ required: true, message: '请输入标题' }]}
          >
            <input style={{ fontSize: 20, fontWeight: 'bold' }} />
          </Form.Item>

          <Form.Item
            label="内容"
            name="content"
            rules={[{ required: true, message: '请输入内容' }]}
          >
            <textarea
              rows={20}
              style={{ fontFamily: 'monospace' }}
              placeholder="支持Markdown格式..."
            />
          </Form.Item>

          <Form.Item>
            <Space>
              <Button type="primary" htmlType="submit" icon={<SaveOutlined />}>
                保存
              </Button>
              <Button onClick={() => setIsEditing(false)}>
                取消
              </Button>
            </Space>
          </Form.Item>
        </Form>
      );
    }

    return (
      <div>
        <div style={{ marginBottom: 16 }}>
          <Space>
            <Button
              icon={<ArrowLeftOutlined />}
              onClick={() => navigate('/')}
            >
              返回
            </Button>
            <Button
              icon={<EditOutlined />}
              onClick={handleEdit}
            >
              编辑
            </Button>
          </Space>
        </div>

        <div style={{ marginBottom: 16 }}>
          <Text type="secondary">
            创建时间: {new Date(document.created_at).toLocaleString()}
          </Text>
          <br />
          <Text type="secondary">
            最后更新: {new Date(document.updated_at).toLocaleString()}
          </Text>
          {document.parent_id && (
            <div>
              <Text type="secondary">
                父文档: <Tag>{document.parent_title || '未知'}</Tag>
              </Text>
            </div>
          )}
        </div>

        {keywords.length > 0 && (
          <div style={{ marginBottom: 16 }}>
            <Title level={4}>相关关键词</Title>
            <Space wrap>
              {keywords.map((keyword, index) => (
                <Tag
                  key={index}
                  color="blue"
                  style={{ cursor: 'pointer' }}
                  onClick={() => handleExpand(keyword)}
                >
                  {keyword}
                </Tag>
              ))}
            </Space>
          </div>
        )}

        <div className="markdown-content">
          <div
            onMouseUp={handleTextSelection}
            style={{ userSelect: 'text', cursor: 'text' }}
          >
            <ReactMarkdown
              remarkPlugins={[remarkGfm]}
              rehypePlugins={[rehypeHighlight]}
            >
              {document.content || '文档内容为空'}
            </ReactMarkdown>
          </div>
        </div>

        {/* 划词扩展浮动菜单 */}
        {showSelectionMenu && (
          <div
            style={{
              position: 'absolute',
              top: selectionPosition.y,
              left: selectionPosition.x,
              transform: 'translateX(-50%)',
              zIndex: 1000,
              backgroundColor: '#fff',
              border: '1px solid #ddd',
              borderRadius: '4px',
              boxShadow: '0 2px 8px rgba(0,0,0,0.15)',
              padding: '8px 12px',
              cursor: 'pointer',
              fontSize: '12px'
            }}
            onMouseLeave={closeSelectionMenu}
          >
            <Button
              type="primary"
              size="small"
              icon={<ExpandOutlined />}
              onClick={handleSelectionExpand}
              loading={isExpanding}
            >
              扩展 "{selectedText.substring(0, 10)}{selectedText.length > 10 ? '...' : ''}"
            </Button>
          </div>
        )}

        {/* 划词扩展提示 */}
        <div style={{ marginTop: 16, padding: '12px', backgroundColor: '#f5f5f5', borderRadius: '4px' }}>
          <Text type="secondary" style={{ fontSize: '12px' }}>
            💡 提示：选中任意文字后，会出现"扩展"按钮，可以扩展你感兴趣的内容
          </Text>
        </div>

        {/* 从内容中提取的加粗关键词 */}
        <div style={{ marginTop: 24 }}>
          <Title level={4}>扩展更多概念</Title>
          <Space wrap>
            {extractBoldKeywords(document.content).map((keyword, index) => (
              <Button
                key={index}
                size="small"
                icon={<ExpandOutlined />}
                onClick={() => handleExpand(keyword)}
                loading={isExpanding}
              >
                扩展 "{keyword}"
              </Button>
            ))}
          </Space>
        </div>
      </div>
    );
  };

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: '40px' }}>
        <Spin size="large" />
        <p>加载文档中...</p>
      </div>
    );
  }

  if (!document) {
    return (
      <div style={{ textAlign: 'center', padding: '40px' }}>
        <p>文档不存在</p>
        <Button type="primary" onClick={() => navigate('/')}>
          返回首页
        </Button>
      </div>
    );
  }

  return (
    <div>
      <Card>
        <Title level={2} style={{ marginBottom: 16 }}>
          {document.title}
          {!document.is_complete && (
            <span style={{ fontSize: 14, color: '#666', marginLeft: 12 }}>
              (生成中...)
            </span>
          )}
        </Title>
        
        {renderDocumentContent()}
      </Card>
    </div>
  );
};

export default DocumentViewer;