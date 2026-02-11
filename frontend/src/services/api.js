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

/**
 * Get treatment plan for an analysis.
 * @param {number} analysisId - Analysis ID
 * @returns {Promise<Object>} Treatment plan
 */
export const getTreatmentPlan = async (analysisId) => {
  try {
    const response = await api.get(`/api/analysis/${analysisId}/treatment-plan`);
    return response.data;
  } catch (error) {
    // If 404, no treatment plan exists - return null instead of throwing
    if (error.response?.status === 404) {
      return null;
    }
    throw new Error(
      error.response?.data?.detail || 'Failed to fetch treatment plan'
    );
  }
};

/**
 * Update a treatment step's completion status.
 * @param {number} planId - Treatment plan ID
 * @param {number} stepNumber - Step number to update
 * @param {boolean} isCompleted - Completion status
 * @param {string} notes - Optional completion notes
 * @returns {Promise<Object>} Updated treatment plan
 */
export const updateTreatmentStep = async (planId, stepNumber, isCompleted, notes = null) => {
  try {
    const response = await api.put(
      `/api/treatment-plan/${planId}/step/${stepNumber}`,
      {
        is_completed: isCompleted,
        completion_notes: notes
      }
    );
    return response.data;
  } catch (error) {
    throw new Error(
      error.response?.data?.detail || 'Failed to update treatment step'
    );
  }
};

/**
 * Upload a progress photo for a treatment plan.
 * @param {number} planId - Treatment plan ID
 * @param {File} imageFile - Image file to upload
 * @param {string} notes - Optional user notes
 * @returns {Promise<Object>} Created progress photo
 */
export const uploadProgressPhoto = async (planId, imageFile, notes = null) => {
  const formData = new FormData();
  formData.append('file', imageFile);
  if (notes) {
    formData.append('user_notes', notes);
  }

  try {
    const response = await api.post(
      `/api/treatment-plan/${planId}/progress-photo`,
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    );
    return response.data;
  } catch (error) {
    throw new Error(
      error.response?.data?.detail || 'Failed to upload progress photo'
    );
  }
};

/**
 * Get recovery timeline for a treatment plan.
 * @param {number} planId - Treatment plan ID
 * @returns {Promise<Object>} Recovery timeline with all photos
 */
export const getRecoveryTimeline = async (planId) => {
  try {
    const response = await api.get(`/api/treatment-plan/${planId}/timeline`);
    return response.data;
  } catch (error) {
    throw new Error(
      error.response?.data?.detail || 'Failed to fetch recovery timeline'
    );
  }
};

/**
 * Compare before/after photos.
 * @param {number} planId - Treatment plan ID
 * @param {number} photoId - Progress photo ID
 * @returns {Promise<Object>} Comparison metrics
 */
export const compareProgress = async (planId, photoId) => {
  try {
    const response = await api.get(
      `/api/treatment-plan/${planId}/compare/${photoId}`
    );
    return response.data;
  } catch (error) {
    throw new Error(
      error.response?.data?.detail || 'Failed to compare progress'
    );
  }
};

/**
 * Delete a progress photo.
 * @param {number} planId - Treatment plan ID
 * @param {number} photoId - Progress photo ID
 * @returns {Promise<Object>} Success message
 */
export const deleteProgressPhoto = async (planId, photoId) => {
  try {
    const response = await api.delete(
      `/api/treatment-plan/${planId}/progress-photo/${photoId}`
    );
    return response.data;
  } catch (error) {
    throw new Error(
      error.response?.data?.detail || 'Failed to delete progress photo'
    );
  }
};

export default api;
