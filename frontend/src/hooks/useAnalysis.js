/**
 * Custom React hook for plant analysis.
 * Manages analysis state and provides methods for analyzing plants.
 */
import { useState, useCallback } from 'react';
import { analyzePlant, getAnalysisHistory, getAnalysis } from '../services/api';

export const useAnalysis = () => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [progress, setProgress] = useState(0);
  const [result, setResult] = useState(null);

  /**
   * Analyze a plant image.
   */
  const analyze = useCallback(async (imageFile) => {
    setLoading(true);
    setError(null);
    setProgress(0);
    setResult(null);

    try {
      const analysisResult = await analyzePlant(imageFile, (progressPercent) => {
        setProgress(progressPercent);
      });

      setResult(analysisResult);
      setProgress(100);
      return analysisResult;
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  /**
   * Reset analysis state.
   */
  const reset = useCallback(() => {
    setLoading(false);
    setError(null);
    setProgress(0);
    setResult(null);
  }, []);

  /**
   * Load an existing analysis result.
   */
  const loadResult = useCallback((analysisData) => {
    setResult(analysisData);
    setProgress(100);
  }, []);

  return {
    loading,
    error,
    progress,
    result,
    analyze,
    reset,
    loadResult,
  };
};

/**
 * Custom hook for fetching analysis history.
 */
export const useAnalysisHistory = () => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [history, setHistory] = useState([]);

  /**
   * Fetch analysis history.
   */
  const fetchHistory = useCallback(async (limit = 50, offset = 0) => {
    setLoading(true);
    setError(null);

    try {
      const data = await getAnalysisHistory(limit, offset);
      setHistory(data);
      return data;
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  /**
   * Refresh history.
   */
  const refresh = useCallback(() => {
    return fetchHistory();
  }, [fetchHistory]);

  return {
    loading,
    error,
    history,
    fetchHistory,
    refresh,
  };
};

/**
 * Custom hook for fetching a specific analysis.
 */
export const useAnalysisDetail = (analysisId) => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [analysis, setAnalysis] = useState(null);

  /**
   * Fetch analysis details.
   */
  const fetch = useCallback(async () => {
    if (!analysisId) return;

    setLoading(true);
    setError(null);

    try {
      const data = await getAnalysis(analysisId);
      setAnalysis(data);
      return data;
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, [analysisId]);

  return {
    loading,
    error,
    analysis,
    fetch,
  };
};
