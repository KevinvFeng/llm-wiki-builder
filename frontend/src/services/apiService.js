import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const apiService = {
  // 获取所有文档
  getDocuments: async () => {
    const response = await axios.get(`${API_BASE_URL}/api/documents`);
    return response.data;
  },

  // 获取单个文档
  getDocument: async (id) => {
    const response = await axios.get(`${API_BASE_URL}/api/documents/${id}`);
    return response.data;
  },

  // 生成知识文档
  generateKnowledge: async (topic, description = '') => {
    const response = await axios.post(`${API_BASE_URL}/api/knowledge/generate`, {
      topic,
      description,
    });
    return response.data;
  },

  // 更新文档
  updateDocument: async (id, content, title) => {
    const response = await axios.put(`${API_BASE_URL}/api/documents/${id}`, {
      content,
      title,
    });
    return response.data;
  },

  // 扩展文档
  expandDocument: async (documentId, keyword) => {
    const response = await axios.post(`${API_BASE_URL}/api/documents/${documentId}/expand`, {
      keyword,
    });
    return response.data;
  },

  // 导出到Obsidian
  exportToObsidian: async () => {
    const response = await axios.post(`${API_BASE_URL}/api/export/obsidian`);
    return response.data;
  },

  // 下载文件
  downloadFile: (filename) => {
    window.open(`${API_BASE_URL}/api/download/${filename}`, '_blank');
  },
};

export default apiService;