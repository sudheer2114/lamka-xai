import axios from 'axios';

// Use explicit localhost URL to bypass Vite proxy issues (ECONNREFUSED) on some Windows machines
const API_BASE_URL = 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Send a query to the LAMKA-XAI backend
 * @param {Object} params - Query parameters
 * @param {string} params.query - User's question
 * @param {Object} params.location - Location info (optional)
 * @param {string} params.language_preference - Preferred response language (optional)
 * @param {boolean} params.include_explanation - Include XAI explanation (default: true)
 */
export const sendQuery = async ({ query, location, language_preference, include_explanation = true, image_base64, chat_history }) => {
  try {
    const response = await api.post('/query', {
      query,
      location,
      language_preference,
      include_explanation,
      image_base64,
      chat_history,
    });
    return response.data;
  } catch (error) {
    console.error('Query error:', error);
    throw error.response?.data || { detail: 'Failed to process query' };
  }
};

/**
 * Detect user location using HTML5 Geolocation, falling back to IP.
 */
export const detectLocation = async () => {
  return new Promise((resolve) => {
    const fetchFromBackend = async (coords = null) => {
      try {
        const payload = coords ? { latitude: coords.latitude, longitude: coords.longitude } : null;
        console.log('Location detection payload:', payload ? `GPS (${payload.latitude}, ${payload.longitude})` : 'IP fallback');
        const response = await api.post('/detect-location', payload);
        resolve(response.data);
      } catch (error) {
        console.error('Location detection error:', error);
        resolve(null);
      }
    };

    if ('geolocation' in navigator) {
      navigator.geolocation.getCurrentPosition(
        (position) => fetchFromBackend(position.coords),
        (error) => {
          console.warn('Geolocation denied/failed. Falling back to IP.', error.message);
          fetchFromBackend(null);
        },
        { enableHighAccuracy: true, timeout: 10000, maximumAge: 300000 }
      );
    } else {
      fetchFromBackend(null);
    }
  });
};

/**
 * Get system health status
 */
export const getHealth = async () => {
  try {
    const response = await api.get('/health');
    return response.data;
  } catch (error) {
    console.error('Health check error:', error);
    return { status: 'unhealthy' };
  }
};

/**
 * Get system statistics
 */
export const getStats = async () => {
  try {
    const response = await api.get('/stats');
    return response.data;
  } catch (error) {
    console.error('Stats error:', error);
    return null;
  }
};

/**
 * Get list of schemes
 * @param {Object} filters - Optional filters
 * @param {string} filters.state - Filter by state
 * @param {string} filters.category - Filter by category
 */
export const getSchemes = async (filters = {}) => {
  try {
    const params = new URLSearchParams();
    if (filters.state) params.append('state', filters.state);
    if (filters.category) params.append('category', filters.category);

    const response = await api.get(`/schemes?${params.toString()}`);
    return response.data;
  } catch (error) {
    console.error('Error fetching schemes:', error);
    throw error;
  }
};

export const getRecommendations = async (profile) => {
  try {
    const response = await api.post('/recommend', { profile });
    return response.data;
  } catch (error) {
    console.error('Error fetching recommendations:', error);
    throw error;
  }
};

export default api;
