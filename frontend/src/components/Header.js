import React from 'react';
import { Layout, Button, Space } from 'antd';
import { ExportOutlined, GithubOutlined } from '@ant-design/icons';
import apiService from '../services/apiService';

const { Header: AntHeader } = Layout;

const Header = () => {
  const handleExport = async () => {
    try {
      const response = await apiService.exportToObsidian();
      if (response.download_url) {
        // 直接使用window.open触发下载
        const fullUrl = `http://localhost:8000${response.download_url}`;
        window.open(fullUrl, '_blank');
      }
    } catch (error) {
      console.error('导出失败:', error);
      alert('导出失败，请检查网络连接或稍后重试');
    }
  };

  return (
    <AntHeader style={{ background: '#fff', padding: '0 16px', boxShadow: '0 2px 8px rgba(0,0,0,0.1)' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', height: '100%' }}>
        <h1 style={{ margin: 0, fontSize: '20px', fontWeight: 'bold' }}>领域知识构建工具</h1>
        <Space>
          <Button
            type="primary"
            icon={<ExportOutlined />}
            onClick={handleExport}
            style={{ backgroundColor: '#52c41a', borderColor: '#52c41a' }}
          >
            导出Obsidian
          </Button>
          <Button
            icon={<GithubOutlined />}
            href="https://github.com"
            target="_blank"
            rel="noopener noreferrer"
          >
            GitHub
          </Button>
        </Space>
      </div>
    </AntHeader>
  );
};

export default Header;