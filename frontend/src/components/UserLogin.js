import React, { useState, useEffect } from 'react';
import { Modal, Button, QRCode, message, Card, Typography, Space, Avatar, Dropdown } from 'antd';
import { UserOutlined, LoginOutlined, LogoutOutlined, SettingOutlined } from '@ant-design/icons';
import apiService from '../services/apiService';

const { Title, Text } = Typography;

const UserLogin = ({ onLoginSuccess }) => {
  const [isModalVisible, setIsModalVisible] = useState(false);
  const [user, setUser] = useState(null);
  const [qrCode, setQrCode] = useState(null);
  const [scene, setScene] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    // 检查本地存储的用户信息
    const savedUser = localStorage.getItem('currentUser');
    if (savedUser) {
      setUser(JSON.parse(savedUser));
      onLoginSuccess(JSON.parse(savedUser));
    }
  }, [onLoginSuccess]);

  useEffect(() => {
    let interval;
    if (scene && isModalVisible) {
      interval = setInterval(async () => {
        try {
          const response = await apiService.checkLoginStatus(scene);
          if (response.status === 'success' && response.user) {
            setUser(response.user);
            localStorage.setItem('currentUser', JSON.stringify(response.user));
            message.success('登录成功！');
            setIsModalVisible(false);
            onLoginSuccess(response.user);
            clearInterval(interval);
          } else if (response.status === 'failed') {
            message.error('登录失败，请重试');
            clearInterval(interval);
          }
        } catch (error) {
          console.error('检查登录状态失败:', error);
        }
      }, 2000);

      return () => clearInterval(interval);
    }
  }, [scene, isModalVisible, onLoginSuccess]);

  const showLoginModal = async () => {
    setIsModalVisible(true);
    setLoading(true);
    try {
      const response = await apiService.getLoginQRCode();
      setQrCode(response.qr_code);
      setScene(response.scene);
    } catch (error) {
      console.error('获取二维码失败:', error);
      message.error('获取二维码失败，使用模拟登录');
      handleMockLogin();
    } finally {
      setLoading(false);
    }
  };

  const handleMockLogin = async () => {
    try {
      const response = await apiService.mockLogin();
      setUser(response.user);
      localStorage.setItem('currentUser', JSON.stringify(response.user));
      message.success('模拟登录成功！');
      setIsModalVisible(false);
      onLoginSuccess(response.user);
    } catch (error) {
      message.error('模拟登录失败');
    }
  };

  const handleLogout = () => {
    setUser(null);
    localStorage.removeItem('currentUser');
    message.success('已退出登录');
    window.location.reload();
  };

  const menuItems = [
    {
      key: 'profile',
      icon: <UserOutlined />,
      label: '个人资料',
    },
    {
      key: 'tokens',
      label: `Token余额: ${user?.tokens || 0}`,
    },
    {
      type: 'divider',
    },
    {
      key: 'logout',
      icon: <LogoutOutlined />,
      label: '退出登录',
      onClick: handleLogout,
    },
  ];

  return (
    <>
      <div style={{ padding: '0 16px' }}>
        {!user ? (
          <Space>
            <Button 
              type="primary" 
              icon={<LoginOutlined />}
              onClick={showLoginModal}
              style={{ backgroundColor: '#1890ff' }}
            >
              微信扫码登录
            </Button>
            <Button 
              onClick={handleMockLogin}
              style={{ backgroundColor: '#52c41a', color: 'white' }}
            >
              模拟登录
            </Button>
          </Space>
        ) : (
          <Dropdown menu={{ items: menuItems }} placement="bottomRight">
            <Space style={{ cursor: 'pointer' }}>
              <Avatar 
                src={user.avatar_url} 
                icon={!user.avatar_url && <UserOutlined />}
              />
              <Text>{user.nickname || user.username}</Text>
            </Space>
          </Dropdown>
        )}
      </div>

      <Modal
        title="微信扫码登录"
        open={isModalVisible}
        onCancel={() => setIsModalVisible(false)}
        footer={[
          <Button key="mock" onClick={handleMockLogin}>
            模拟登录（开发环境）
          </Button>,
          <Button key="cancel" onClick={() => setIsModalVisible(false)}>
            取消
          </Button>
        ]}
        width={400}
      >
        <div style={{ textAlign: 'center', padding: 20 }}>
          <Title level={4}>请使用微信扫描二维码登录</Title>
          {loading ? (
            <div style={{ padding: 40 }}>加载中...</div>
          ) : (
            qrCode && <QRCode value={qrCode} size={200} />
          )}
          <Text type="secondary" style={{ marginTop: 16, display: 'block' }}>
            扫码后请在微信中确认登录
          </Text>
        </div>
      </Modal>
    </>
  );
};

export default UserLogin;