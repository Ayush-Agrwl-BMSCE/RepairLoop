// src/services/api.js
/**
 * Thin fetch wrapper around the RepairLoop FastAPI backend.
 *
 * Every function returns parsed JSON and throws an ApiError with a readable
 * message when the API answers with a non-2xx status (FastAPI validation
 * errors arrive as `detail`).
 */

// Relative by default: the Vite dev server proxies `/api` to FastAPI (see
// vite.config.js). Set VITE_API_BASE_URL when the frontend is served separately.
const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || '/api').replace(
  /\/+$/,
  ''
)

export class ApiError extends Error {
  constructor(message, status) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

function toQuery(params = {}) {
  const searchParams = new URLSearchParams()
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') {
      searchParams.set(key, String(value))
    }
  })
  const query = searchParams.toString()
  return query ? `?${query}` : ''
}

async function request(path, { method = 'GET', body } = {}) {
  let response
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      method,
      headers: body ? { 'Content-Type': 'application/json' } : undefined,
      body: body ? JSON.stringify(body) : undefined,
    })
  } catch {
    throw new ApiError(
      `Cannot reach the RepairLoop API (${API_BASE_URL}). Is the FastAPI server running?`,
      0
    )
  }

  const text = await response.text()
  let data = null
  if (text) {
    try {
      data = JSON.parse(text)
    } catch {
      data = text
    }
  }

  if (!response.ok) {
    let message = `Request failed with status ${response.status}`
    if (data && typeof data.detail === 'string') {
      message = data.detail
    } else if (Array.isArray(data?.detail)) {
      message = data.detail
        .map((error) => error.msg || error.message || 'Invalid value')
        .join(', ')
    }
    throw new ApiError(message, response.status)
  }

  return data
}

export const productsApi = {
  list: (filters = {}) => request(`/products${toQuery(filters)}`),
  get: (productId) => request(`/products/${productId}`),
  getBySerial: (serialNumber) =>
    request(`/products/serial/${encodeURIComponent(serialNumber)}`),
  create: (payload) => request('/products', { method: 'POST', body: payload }),
  update: (productId, payload) =>
    request(`/products/${productId}`, { method: 'PUT', body: payload }),
  remove: (productId) => request(`/products/${productId}`, { method: 'DELETE' }),
}

export const repairsApi = {
  list: (filters = {}) => request(`/repairs${toQuery(filters)}`),
  get: (repairId) => request(`/repairs/${repairId}`),
  byProduct: (productId) => request(`/repairs/product/${productId}`),
  create: (payload) => request('/repairs', { method: 'POST', body: payload }),
}

export const lifecycleApi = {
  list: (filters = {}) => request(`/lifecycle${toQuery(filters)}`),
  byProduct: (productId) => request(`/lifecycle/product/${productId}`),
  create: (payload) => request('/lifecycle', { method: 'POST', body: payload }),
}

export const analyticsApi = {
  summary: (filters = {}) => request(`/analytics/summary${toQuery(filters)}`),
  statusDistribution: (filters = {}) =>
    request(`/analytics/status-distribution${toQuery(filters)}`),
  categoryDistribution: (filters = {}) =>
    request(`/analytics/category-distribution${toQuery(filters)}`),
  repairTrends: (filters = {}) =>
    request(`/analytics/repair-trends${toQuery(filters)}`),
  commonFaultyParts: (filters = {}) =>
    request(`/analytics/common-faulty-parts${toQuery(filters)}`),
  repairCostByCategory: (filters = {}) =>
    request(`/analytics/repair-cost-by-category${toQuery(filters)}`),
  lifecycleDistribution: (filters = {}) =>
    request(`/analytics/lifecycle-distribution${toQuery(filters)}`),
  recentRepairs: (filters = {}) =>
    request(`/analytics/recent-repairs${toQuery(filters)}`),
}

export { API_BASE_URL }
