const API_BASE = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

async function request(path, options = {}) {
  const headers = {
    'Content-Type': 'application/json',
    ...(options.headers || {}),
  }

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  })

  let data = null
  try {
    data = await response.json()
  } catch {
    data = null
  }

  if (!response.ok) {
    const error = new Error(extractError(data) || 'Request failed.')
    error.status = response.status
    error.data = data
    throw error
  }

  return data
}

function extractError(data) {
  if (!data) return ''
  if (typeof data.detail === 'string') return data.detail
  if (typeof data.message === 'string') return data.message
  const firstKey = Object.keys(data)[0]
  if (!firstKey) return ''
  const value = data[firstKey]
  if (Array.isArray(value)) return value[0]
  if (typeof value === 'string') return value
  return ''
}

export function registerParticipant(payload) {
  return request('/api/register/', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function adminLogin(username, password) {
  return request('/api/admin/login/', {
    method: 'POST',
    body: JSON.stringify({ username, password }),
  })
}

export function lookupCode(code, token) {
  return request(`/api/admin/lookup/?code=${encodeURIComponent(code)}`, {
    headers: { Authorization: `Bearer ${token}` },
  })
}

export function listRegistrations(token) {
  return request('/api/admin/registrations/', {
    headers: { Authorization: `Bearer ${token}` },
  })
}

export function giveWelcomePack(id, token) {
  return request(`/api/admin/registrations/${id}/welcome-pack/`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${token}` },
  })
}

export function proceedAsIs(id, token) {
  return request(`/api/admin/registrations/${id}/proceed/`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${token}` },
  })
}

export function opsSummary(token) {
  return request('/api/ops/summary/', {
    headers: { Authorization: `Bearer ${token}` },
  })
}

export function startReminderJob(token, audience = 'not_sent') {
  return request('/api/ops/reminders/start/', {
    method: 'POST',
    headers: { Authorization: `Bearer ${token}` },
    body: JSON.stringify({ audience }),
  })
}

export function startCertificateJob(token) {
  return request('/api/ops/certificates/start/', {
    method: 'POST',
    headers: { Authorization: `Bearer ${token}` },
    body: JSON.stringify({}),
  })
}

export function getOpsJob(jobId, token) {
  return request(`/api/ops/jobs/${jobId}/`, {
    headers: { Authorization: `Bearer ${token}` },
  })
}

export function retryFailedOpsJob(jobId, token) {
  return request(`/api/ops/jobs/${jobId}/retry-failed/`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${token}` },
  })
}

export function reminderPreviewUrl() {
  return `${API_BASE}/api/ops/reminders/preview/`
}

export function certificatePreviewUrl(code = '') {
  const qs = code ? `?code=${encodeURIComponent(code)}` : ''
  return `${API_BASE}/api/ops/certificates/preview/${qs}`
}
