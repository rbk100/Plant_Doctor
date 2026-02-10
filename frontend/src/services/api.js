/**
 * API client for Plant Doctor backend.
 * Handles all HTTP requests to the FastAPI server.
 */
import axios from 'axios';

// Get API base URL from environment variable or default to localhost
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Create axios instance with default config
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000, // 30 seconds for ML inference
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for logging
api.interceptors.request.use(
  (config) => {
    console.log(`API Request: ${config.method.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => {
    console.error('API Request Error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => {
    console.log(`API Response: ${response.status} ${response.config.url}`);
    return response;
  },
  (error) => {
    console.error('API Response Error:', error);
    if (error.response) {
      // Server responded with error
      console.error('Error data:', error.response.data);
      console.error('Error status:', error.response.status);
    } else if (error.request) {
      // Request made but no response
      console.error('No response received:', error.request);
    } else {
      // Error in request setup
      console.error('Request setup error:', error.message);
    }
    return Promise.reject(error);
  }
);

/**
 * Analyze a plant image.
 * @param {File} imageFile - The image file to analyze
 * @param {Function} onProgress - Callback for upload progress (0-100)
 * @returns {Promise<Object>} Analysis result
 */
export const analyzePlant = async (imageFile, onProgress) => {
  const formData = new FormData();
  formData.append('file', imageFile);

  try {
    const response = await api.post('/api/analyze', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      onUploadProgress: (progressEvent) => {
        if (onProgress && progressEvent.total) {
          const percentCompleted = Math.round(
            (progressEvent.loaded * 100) / progressEvent.total
          );
          onProgress(percentCompleted);
        }
      },
    });

    return response.data;
  } catch (error) {
    throw new Error(
      error.response?.data?.detail || 'Failed to analyze plant image'
    );
  }
};

/**
 * Get analysis history.
 * @param {number} limit - Maximum number of results
 * @param {number} offset - Number of results to skip
 * @returns {Promise<Array>} List of analysis summaries
 */
export const getAnalysisHistory = async (limit = 50, offset = 0) => {
  try {
    const response = await api.get('/api/history', {
      params: { limit, offset },
    });
    return response.data;
  } catch (error) {
    throw new Error(
      error.response?.data?.detail || 'Failed to fetch analysis history'
    );
  }
};

/**
 * Get a specific analysis by ID.
 * @param {number} analysisId - Analysis ID
 * @returns {Promise<Object>} Analysis result
 */
export const getAnalysis = async (analysisId) => {
  try {
    const response = await api.get(`/api/analysis/${analysisId}`);
    return response.data;
  } catch (error) {
    throw new Error(
      error.response?.data?.detail || 'Failed to fetch analysis'
    );
  }
};

/**
 * Delete an analysis.
 * @param {number} analysisId - Analysis ID
 * @returns {Promise<Object>} Success message
 */
export const deleteAnalysis = async (analysisId) => {
  try {
    const response = await api.delete(`/api/analysis/${analysisId}`);
    return response.data;
  } catch (error) {
    throw new Error(
      error.response?.data?.detail || 'Failed to delete analysis'
    );
  }
};

/**
 * Get API statistics.
 * @returns {Promise<Object>} Statistics
 */
export const getStatistics = async () => {
  try {
    const response = await api.get('/api/stats');
    return response.data;
  } catch (error) {
    throw new Error(
      error.response?.data?.detail || 'Failed to fetch statistics'
    );
  }
};

/**
 * Check API health.
 * @returns {Promise<Object>} Health status
 */
export const checkHealth = async () => {
  try {
    const response = await api.get('/health');
    return response.data;
  } catch (error) {
    throw new Error('API is not available');
  }
};

export default api;
