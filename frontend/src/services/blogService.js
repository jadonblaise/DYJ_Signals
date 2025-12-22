// frontend/src/services/blogService.js

import api from './api';

const blogService = {
  // Get blog categories
  getCategories: async () => {
    const response = await api.get('/blog/categories/');
    return response.data;
  },

  // Get blog posts
  getPosts: async (params = {}) => {
    const response = await api.get('/blog/posts/', { params });
    return response.data;
  },

  // Get single blog post
  getPost: async (slug) => {
    const response = await api.get(`/blog/posts/${slug}/`);
    return response.data;
  },

  // Get blog stats
  getStats: async () => {
    const response = await api.get('/blog/stats/');
    return response.data;
  },

  // Create comment
  createComment: async (commentData) => {
    const response = await api.post('/blog/comments/create/', commentData);
    return response.data;
  },

  // Get post comments
  getPostComments: async (slug) => {
    const response = await api.get(`/blog/posts/${slug}/comments/`);
    return response.data;
  },

  // Update comment
  updateComment: async (id, content) => {
    const response = await api.patch(`/blog/comments/${id}/update/`, { content });
    return response.data;
  },

  // Delete comment
  deleteComment: async (id) => {
    const response = await api.delete(`/blog/comments/${id}/delete/`);
    return response.data;
  },
};

export default blogService;