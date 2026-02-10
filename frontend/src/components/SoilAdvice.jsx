import { motion } from 'framer-motion'
import { Droplets, TestTubes, Sprout, Lightbulb } from 'lucide-react'

const SoilAdvice = ({ recommendation }) => {
  if (!recommendation) return null

  const {
    soil_type,
    ph_range,
    amendments,
    drainage,
    description
  } = recommendation

  return (
    <div className="space-y-6">
      {/* Soil Type */}
      <div>
        <div className="section-header">
          <div className="section-icon" style={{ background: 'linear-gradient(135deg, #d1fae5, #e2ede3)' }}>
            <Sprout size={16} className="text-primary-600" />
          </div>
          <h4 className="text-sm font-semibold text-earth-900 m-0">Recommended Soil Type</h4>
        </div>

        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="p-5 rounded-2xl"
          style={{ background: 'linear-gradient(135deg, #f4f7f4, #faf8f5)', border: '1px solid rgba(0,0,0,0.04)' }}
        >
          <p className="text-lg font-bold text-earth-900 m-0 mb-2" style={{ textTransform: 'capitalize' }}>
            {soil_type.replace('_', ' ')}
          </p>
          <p className="text-sm text-earth-600 m-0 leading-relaxed">{description}</p>
        </motion.div>
      </div>

      {/* pH and Drainage Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="stat-card"
        >
          <div className="section-icon mx-auto mb-3" style={{ background: 'linear-gradient(135deg, #eff6ff, #dbeafe)' }}>
            <TestTubes size={16} className="text-blue-600" />
          </div>
          <p className="text-xs text-earth-500 mb-1 m-0">Optimal pH Range</p>
          <p className="text-2xl font-bold text-primary-600 m-0">{ph_range}</p>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="stat-card"
        >
          <div className="section-icon mx-auto mb-3" style={{ background: 'linear-gradient(135deg, #ecfdf5, #d1fae5)' }}>
            <Droplets size={16} className="text-primary-600" />
          </div>
          <p className="text-xs text-earth-500 mb-1 m-0">Drainage</p>
          <p className="text-lg font-bold text-earth-800 m-0">{drainage}</p>
        </motion.div>
      </div>

      {/* pH Testing Tip */}
      <div className="info-box info-box-blue flex items-start gap-3">
        <Lightbulb size={16} className="mt-0.5 flex-shrink-0" />
        <p className="text-sm m-0">
          <strong>Tip:</strong> Test your soil pH with an inexpensive soil test kit from any garden center. Adjust pH gradually using amendments.
        </p>
      </div>

      {/* Amendments */}
      <div>
        <div className="section-header">
          <div className="section-icon" style={{ background: 'linear-gradient(135deg, #fef3c7, #fde68a)' }}>
            <Droplets size={16} className="text-amber-600" />
          </div>
          <h4 className="text-sm font-semibold text-earth-900 m-0">Soil Amendments</h4>
        </div>

        <div className="space-y-2">
          {amendments.map((amendment, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.1 * index }}
              className="task-item"
            >
              <div className="flex-shrink-0 w-2 h-2 rounded-full mt-2" style={{ background: 'linear-gradient(135deg, #059669, #538a5d)' }} />
              <p className="text-sm text-earth-700 m-0">{amendment}</p>
            </motion.div>
          ))}
        </div>

        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.4 }}
          className="mt-4 info-box info-box-primary"
        >
          <p className="text-sm m-0">
            <strong>Application Tip:</strong> Apply amendments in spring or fall. Mix thoroughly into the top 6-8 inches of soil and water well after application.
          </p>
        </motion.div>
      </div>
    </div>
  )
}

export default SoilAdvice
