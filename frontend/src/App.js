import React from 'react';
import { Layout } from 'antd';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Sidebar from './components/Sidebar';
import KnowledgeBuilder from './components/KnowledgeBuilder';
import DocumentViewer from './components/DocumentViewer';
import Header from './components/Header';

const { Content } = Layout;

function App() {
  return (
    <Router>
      <Layout>
        <Header />
        <Layout>
          <Sidebar />
          <Layout style={{ padding: '0 24px 24px' }}>
            <Content
              style={{
                padding: 24,
                margin: 0,
                minHeight: 280,
                background: '#fff',
                borderRadius: 8,
              }}
            >
              <Routes>
                <Route path="/" element={<KnowledgeBuilder />} />
                <Route path="/document/:id" element={<DocumentViewer />} />
              </Routes>
            </Content>
          </Layout>
        </Layout>
      </Layout>
    </Router>
  );
}

export default App;