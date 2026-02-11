import { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Camera, Calendar, TrendingUp, Plus, X,
  ChevronLeft, ChevronRight, Clock, Sparkles, ArrowLeftRight
} from 'lucide-react'
import { getRecoveryTimeline, uploadProgressPhoto, compareProgress } from '../services/api'

const RecoveryTimeline = ({ treatmentPlanId }) => {
  const [timeline, setTimeline] = useState(null)
  const [loading, setLoading] = useState(true)
  const [uploading, setUploading] = useState(false)
  const [selectedPhotoIndex, setSelectedPhotoIndex] = useState(null)
  const [compareMode, setCompareMode] = useState(false)
  const [comparisonData, setComparisonData] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetchTimeline()
  }, [treatmentPlanId])

  const fetchTimeline = async () => {
    try {
      setLoading(true)
      setError(null)
      const data = await getRecoveryTimeline(treatmentPlanId)
      setTimeline(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handlePhotoUpload = async (event) => {
    const file = event.target.files[0]
    if (!file) return

    try {
      setUploading(true)
      setError(null)
      await uploadProgressPhoto(treatmentPlanId, file, null)
      await fetchTimeline()
    } catch (err) {
      setError(err.message)
    } finally {
      setUploading(false)
    }
  }

  const handleCompare = async (photoId) => {
    try {
      setError(null)
      const data = await compareProgress(treatmentPlanId, photoId)
      setComparisonData(data)
      setCompareMode(true)
    } catch (err) {
      setError(err.message)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center py-12">
        <div className="w-8 h-8 border-4 border-primary-200 border-t-primary-600 rounded-full animate-spin" />
      </div>
    )
  }

  if (!timeline) {
    return (
      <div className="text-center py-12">
        <p className="text-earth-600">No timeline data available</p>
      </div>
    )
  }

  const allPhotos = [
    {
      type: 'initial',
      path: timeline.initial_photo_path,
      date: timeline.treatment_start_date,
      days: 0,
      label: 'Initial Photo'
    },
    ...timeline.progress_photos.map(photo => ({
      type: 'progress',
      ...photo,
      path: photo.image_path,
      date: photo.upload_date,
      days: photo.days_since_treatment_start,
      label: `Day ${photo.days_since_treatment_start}`
    }))
  ]

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="space-y-6"
    >
      {/* Header */}
      <div className="plant-card">
        <div className="flex items-start justify-between mb-4">
          <div>
            <div className="flex items-center gap-3 mb-2">
              <div className="section-icon bg-primary-100">
                <TrendingUp size={18} className="text-primary-600" />
              </div>
              <h3 className="text-xl font-bold text-earth-900 m-0">
                Recovery Timeline
              </h3>
            </div>
            <p className="text-sm text-earth-600">
              Track your plant's healing journey over time
            </p>
          </div>

          <div className="text-right">
            <div className="flex items-center gap-2 text-primary-600 mb-1">
              <Clock size={16} />
              <span className="text-sm font-semibold">
                {timeline.total_days_elapsed} days
              </span>
            </div>
            {timeline.overall_improvement !== null && (
              <div className="text-xs text-earth-600">
                {Math.round(timeline.overall_improvement)}% improvement
              </div>
            )}
          </div>
        </div>

        {/* Upload Button */}
        <label className="btn-primary inline-flex items-center gap-2 cursor-pointer">
          <input
            type="file"
            accept="image/*"
            onChange={handlePhotoUpload}
            disabled={uploading}
            className="hidden"
          />
          {uploading ? (
            <>
              <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
              Uploading...
            </>
          ) : (
            <>
              <Plus size={18} />
              Add Progress Photo
            </>
          )}
        </label>
      </div>

      {/* Timeline Grid */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
        <AnimatePresence>
          {allPhotos.map((photo, index) => (
            <motion.div
              key={photo.id || 'initial'}
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.9 }}
              transition={{ delay: index * 0.05 }}
              className="group relative"
            >
              <div
                className="card cursor-pointer overflow-hidden"
                onClick={() => setSelectedPhotoIndex(index)}
              >
                {/* Photo */}
                <div className="aspect-square rounded-lg overflow-hidden mb-3 bg-earth-50">
                  <img
                    src={photo.path}
                    alt={photo.label}
                    className="w-full h-full object-cover transition-transform duration-300 group-hover:scale-110"
                  />
                </div>

                {/* Info */}
                <div className="space-y-1">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold text-primary-600">
                      {photo.label}
                    </span>
                    {photo.type === 'progress' && photo.ai_health_assessment && (
                      <span className={`text-xs px-2 py-0.5 rounded-full ${photo.ai_health_assessment === 'healthy'
                        ? 'bg-primary-100 text-primary-700'
                        : 'bg-orange-100 text-orange-700'
                        }`}>
                        {photo.ai_health_assessment}
                      </span>
                    )}
                  </div>

                  <p className="text-xs text-earth-500">
                    {new Date(photo.date).toLocaleDateString()}
                  </p>

                  {photo.type === 'progress' && photo.user_notes && (
                    <p className="text-xs text-earth-600 line-clamp-2 mt-2">
                      {photo.user_notes}
                    </p>
                  )}
                </div>

                {/* Compare Button */}
                {photo.type === 'progress' && (
                  <motion.button
                    whileHover={{ scale: 1.05 }}
                    whileTap={{ scale: 0.95 }}
                    onClick={(e) => {
                      e.stopPropagation()
                      handleCompare(photo.id)
                    }}
                    className="absolute top-2 right-2 p-2 bg-white/90 backdrop-blur-sm rounded-lg shadow-md opacity-0 group-hover:opacity-100 transition-opacity"
                  >
                    <ArrowLeftRight size={14} className="text-primary-600" />
                  </motion.button>
                )}
              </div>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>

      {/* Photo Viewer Modal */}
      <AnimatePresence>
        {selectedPhotoIndex !== null && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black/80 z-50 flex items-center justify-center p-4"
            onClick={() => setSelectedPhotoIndex(null)}
          >
            <motion.div
              initial={{ scale: 0.9 }}
              animate={{ scale: 1 }}
              exit={{ scale: 0.9 }}
              className="relative max-w-4xl w-full"
              onClick={(e) => e.stopPropagation()}
            >
              {/* Navigation */}
              <div className="absolute top-4 left-4 right-4 flex items-center justify-between z-10">
                <button
                  onClick={() => setSelectedPhotoIndex(Math.max(0, selectedPhotoIndex - 1))}
                  disabled={selectedPhotoIndex === 0}
                  className="p-2 bg-white/90 backdrop-blur-sm rounded-lg disabled:opacity-50"
                >
                  <ChevronLeft size={20} />
                </button>

                <button
                  onClick={() => setSelectedPhotoIndex(null)}
                  className="p-2 bg-white/90 backdrop-blur-sm rounded-lg"
                >
                  <X size={20} />
                </button>

                <button
                  onClick={() => setSelectedPhotoIndex(Math.min(allPhotos.length - 1, selectedPhotoIndex + 1))}
                  disabled={selectedPhotoIndex === allPhotos.length - 1}
                  className="p-2 bg-white/90 backdrop-blur-sm rounded-lg disabled:opacity-50"
                >
                  <ChevronRight size={20} />
                </button>
              </div>

              {/* Photo */}
              <div className="bg-white rounded-2xl overflow-hidden">
                <img
                  src={allPhotos[selectedPhotoIndex].path}
                  alt={allPhotos[selectedPhotoIndex].label}
                  className="w-full max-h-[70vh] object-contain"
                />

                <div className="p-6">
                  <h3 className="text-xl font-bold text-earth-900 mb-2">
                    {allPhotos[selectedPhotoIndex].label}
                  </h3>
                  <p className="text-sm text-earth-600 mb-4">
                    {new Date(allPhotos[selectedPhotoIndex].date).toLocaleDateString('en-US', {
                      weekday: 'long',
                      year: 'numeric',
                      month: 'long',
                      day: 'numeric'
                    })}
                  </p>

                  {allPhotos[selectedPhotoIndex].user_notes && (
                    <div className="info-box info-box-primary">
                      <p className="text-sm">{allPhotos[selectedPhotoIndex].user_notes}</p>
                    </div>
                  )}
                </div>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Comparison Modal */}
      <AnimatePresence>
        {compareMode && comparisonData && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black/80 z-50 flex items-center justify-center p-4"
            onClick={() => setCompareMode(false)}
          >
            <motion.div
              initial={{ scale: 0.9 }}
              animate={{ scale: 1 }}
              exit={{ scale: 0.9 }}
              className="bg-white rounded-2xl max-w-4xl w-full max-h-[90vh] overflow-auto"
              onClick={(e) => e.stopPropagation()}
            >
              <div className="p-6">
                <div className="flex items-center justify-between mb-6">
                  <h3 className="text-2xl font-bold text-earth-900">
                    Before & After Comparison
                  </h3>
                  <button
                    onClick={() => setCompareMode(false)}
                    className="p-2 hover:bg-earth-100 rounded-lg"
                  >
                    <X size={20} />
                  </button>
                </div>

                {/* Metrics */}
                <div className="space-y-4">
                  <div className="info-box info-box-primary">
                    <div className="flex items-center gap-3">
                      <TrendingUp size={20} />
                      <div className="flex-1">
                        <p className="text-sm font-medium mb-1">Overall Improvement</p>
                        <div className="flex items-center gap-3">
                          <div className="flex-1 h-2 bg-earth-100 rounded-full overflow-hidden">
                            <motion.div
                              initial={{ width: 0 }}
                              animate={{ width: `${comparisonData.improvement_percentage}%` }}
                              transition={{ duration: 1, delay: 0.2 }}
                              className="h-full bg-gradient-to-r from-primary-500 to-primary-600 rounded-full"
                            />
                          </div>
                          <span className="text-lg font-bold text-primary-600">
                            {Math.round(comparisonData.improvement_percentage)}%
                          </span>
                        </div>
                      </div>
                    </div>
                  </div>

                  <div className="grid grid-cols-2 gap-4">
                    <div className="card text-center">
                      <Calendar className="mx-auto mb-2 text-primary-600" size={24} />
                      <p className="text-2xl font-bold text-earth-900">
                        {comparisonData.days_elapsed}
                      </p>
                      <p className="text-xs text-earth-600">Days Elapsed</p>
                    </div>

                    <div className="card text-center">
                      <Sparkles className="mx-auto mb-2 text-primary-600" size={24} />
                      <p className="text-2xl font-bold text-earth-900">
                        {comparisonData.visible_improvements.length}
                      </p>
                      <p className="text-xs text-earth-600">Improvements</p>
                    </div>
                  </div>

                  {comparisonData.visible_improvements.length > 0 && (
                    <div className="card">
                      <h4 className="text-sm font-semibold text-earth-900 mb-3">
                        Visible Improvements
                      </h4>
                      <ul className="space-y-2">
                        {comparisonData.visible_improvements.map((improvement, idx) => (
                          <li key={idx} className="flex items-start gap-2 text-sm text-earth-700">
                            <Sparkles size={14} className="text-primary-500 mt-0.5 flex-shrink-0" />
                            <span>{improvement}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Error Display */}
      <AnimatePresence>
        {error && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0 }}
            className="info-box info-box-danger"
          >
            <p className="text-sm">{error}</p>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  )
}

export default RecoveryTimeline
