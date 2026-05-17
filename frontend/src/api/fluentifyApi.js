const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:5000'

async function apiRequest(endpoint, payload = {}, method = 'POST') {
  try {
    const options = {
      method,
      headers: {
        'Content-Type': 'application/json',
      },
    }

    if (method !== 'GET') {
      options.body = JSON.stringify(payload)
    }

    const response = await fetch(`${API_BASE_URL}${endpoint}`, options)

    let data = null

    try {
      data = await response.json()
    } catch {
      data = null
    }

    if (!response.ok) {
      return {
        success: false,
        error:
          data?.error ||
          data?.message ||
          'The server could not complete this request. Please try again.',
      }
    }

    return data
  } catch (error) {
    console.error('API connection error:', error)

    return {
      success: false,
      error:
        'Cannot connect to the backend server. Please make sure the Flask API is running.',
    }
  }
}

export function checkBackendHealth() {
  return apiRequest('/api/health', {}, 'GET')
}

export function detectText(text) {
  return apiRequest('/api/detect', {
    text,
  })
}

export function humanizeText(text, tone = 'natural') {
  return apiRequest('/api/humanize', {
    text,
    tone,
  })
}

export function chatWithFluentify(text, action = 'improve', tone = 'natural') {
  return apiRequest('/api/chat', {
    text,
    action,
    tone,
  })
}