// frontend/src/services/subscriptionService.js

import api from './api';

const subscriptionService = {
  // Get all subscription plans
  getPlans: async () => {
    const response = await api.get('/subscriptions/plans/');
    return response.data;
  },

  // Get plan by slug
  getPlan: async (slug) => {
    const response = await api.get(`/subscriptions/plans/${slug}/`);
    return response.data;
  },

  // Create payment
  createPayment: async (paymentData) => {
    const response = await api.post('/subscriptions/payments/create/', paymentData);
    return response.data;
  },

  // Get user's payments
  getPayments: async () => {
    const response = await api.get('/subscriptions/payments/');
    return response.data;
  },

  // Get payment by ID
  getPayment: async (paymentId) => {
    const response = await api.get(`/subscriptions/payments/${paymentId}/`);
    return response.data;
  },

  // Verify payment
  verifyPayment: async (paymentId) => {
    const response = await api.post(`/subscriptions/payments/${paymentId}/verify/`);
    return response.data;
  },

  // Get payment status
  getPaymentStatus: async (paymentId) => {
    const response = await api.get(`/subscriptions/payments/${paymentId}/status/`);
    return response.data;
  },

  // Get user's subscriptions
  getSubscriptions: async () => {
    const response = await api.get('/subscriptions/subscriptions/');
    return response.data;
  },

  // Get active subscription
  getActiveSubscription: async () => {
    try {
      const response = await api.get('/subscriptions/subscriptions/active/');
      return response.data;
    } catch (error) {
      if (error.response?.status === 404) {
        return null;
      }
      throw error;
    }
  },

  // Cancel subscription
  cancelSubscription: async (subscriptionId) => {
    const response = await api.post(`/subscriptions/subscriptions/${subscriptionId}/cancel/`);
    return response.data;
  },

  // Get payment wallet address
  getPaymentAddress: async () => {
    const response = await api.get('/subscriptions/payment-address/');
    return response.data;
  },
};

export default subscriptionService;


