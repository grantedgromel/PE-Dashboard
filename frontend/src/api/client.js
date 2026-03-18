import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 15_000,
})

// Deals
export const getDeals = (params) => api.get('/deals', { params }).then(r => r.data)
export const getDeal = (id) => api.get(`/deals/${id}`).then(r => r.data)

// Analytics
export const getSummary = (params) => api.get('/analytics/summary', { params }).then(r => r.data)
export const getBySector = (params) => api.get('/analytics/by-sector', { params }).then(r => r.data)
export const getByGeography = (params) => api.get('/analytics/by-geography', { params }).then(r => r.data)
export const getByMonth = (params) => api.get('/analytics/by-month', { params }).then(r => r.data)
export const getDealSizeDistribution = (params) => api.get('/analytics/deal-size-distribution', { params }).then(r => r.data)
export const getMultiples = (params) => api.get('/analytics/multiples', { params }).then(r => r.data)
export const getMultiplesTrend = (params) => api.get('/analytics/multiples-trend', { params }).then(r => r.data)

// Pipeline
export const triggerPipeline = () => api.post('/pipeline/trigger').then(r => r.data)
export const getPipelineStatus = () => api.get('/pipeline/status').then(r => r.data)

export default api
