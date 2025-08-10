import React, { useState, useEffect } from 'react';
import { Layout, Tree, Spin, Empty } from 'antd';
import { useNavigate } from 'react-router-dom';
import apiService from '../services/apiService';

const { Sider } = Layout;

const Sidebar = () => {
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(false);
  const [selectedKeys, setSelectedKeys] = useState([]);
  const navigate = useNavigate();

  useEffect(() => {
    fetchDocuments();
    // 设置定时刷新
    const interval = setInterval(fetchDocuments, 5000);
    return () => clearInterval(interval);
  }, []);

  const fetchDocuments = async () => {
    try {
      setLoading(true);
      const response = await apiService.getDocuments();
      setDocuments(response.documents || []);
    } catch (error) {
      console.error('获取文档失败:', error);
    } finally {
      setLoading(false);
    }
  };

  const buildTreeData = (docs) => {
    const docMap = new Map();
    docs.forEach(doc => docMap.set(doc.id, { ...doc, children: [] }));
    
    const treeData = [];
    docs.forEach(doc => {
      if (doc.parent_id && docMap.has(doc.parent_id)) {
        docMap.get(doc.parent_id).children.push(docMap.get(doc.id));
      } else {
        treeData.push(docMap.get(doc.id));
      }
    });

    return treeData.map(doc => ({
      title: (
        <span className={doc.is_complete ? '' : 'loading-text'}>
          {doc.title}
          {!doc.is_complete && ' (生成中...)'}
        </span>
      ),
      key: doc.id,
      children: doc.children ? doc.children.map(child => ({
        title: (
          <span className={child.is_complete ? '' : 'loading-text'}>
            {child.title}
            {!child.is_complete && ' (生成中...)'}
          </span>
        ),
        key: child.id,
        children: []
      })) : []
    }));
  };

  const handleTreeSelect = (selectedKeys) => {
    if (selectedKeys.length > 0) {
      setSelectedKeys(selectedKeys);
      navigate(`/document/${selectedKeys[0]}`);
    }
  };

  return (
    <Sider
      width={300}
      style={{
        background: '#fff',
        borderRight: '1px solid #f0f0f0',
      }}
    >
      <div style={{ padding: '16px', borderBottom: '1px solid #f0f0f0' }}>
        <h3 style={{ margin: 0 }}>知识文档</h3>
      </div>
      
      <div style={{ padding: '16px', overflow: 'auto', height: 'calc(100vh - 120px)' }}>
        {loading ? (
          <div style={{ textAlign: 'center', padding: '40px' }}>
            <Spin />
          </div>
        ) : documents.length === 0 ? (
          <Empty description="暂无文档，开始创建你的第一个知识文档吧" />
        ) : (
          <Tree
            className="knowledge-tree"
            treeData={buildTreeData(documents)}
            selectedKeys={selectedKeys}
            onSelect={handleTreeSelect}
            defaultExpandAll
            showLine
            showIcon={false}
          />
        )}
      </div>
    </Sider>
  );
};

export default Sidebar;