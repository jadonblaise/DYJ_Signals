// frontend/src/services/testimonialService.js

import api from './api';

const testimonialService = {
  // Get public testimonials
  getTestimonials: async () => {
    const response = await api.get('/testimonials/');
    return response.data;
  },

  // Create testimonial
  createTestimonial: async (testimonialData) => {
    const formData = new FormData();
    Object.keys(testimonialData).forEach(key => {
      formData.append(key, testimonialData[key]);
    });

    const response = await api.post('/testimonials/create/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  // Get user's testimonials
  getUserTestimonials: async () => {
    const response = await api.get('/testimonials/my-testimonials/');
    return response.data;
  },

  // Update testimonial
  updateTestimonial: async (id, testimonialData) => {
    const response = await api.patch(`/testimonials/${id}/update/`, testimonialData);
    return response.data;
  },

  // Delete testimonial
  deleteTestimonial: async (id) => {
    const response = await api.delete(`/testimonials/${id}/delete/`);
    return response.data;
  },
};

export default testimonialService;