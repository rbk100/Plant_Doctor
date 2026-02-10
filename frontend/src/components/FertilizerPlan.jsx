import { motion } from 'framer-motion'
import { FlaskConical, Calendar, Leaf as LeafIcon, Beaker } from 'lucide-react'

const FertilizerPlan = ({ recommendation }) => {
  if (!recommendation) return null

  const {
    npk_ratio,
    nitrogen_level,
    phosphorus_level,
    potassium_level,
    application_frequency,
    organic_options,
    synthetic_options,
    special_notes
  } = recommendation

  const getNutrientData = (level) => {
    if (level === 'high') return { width: '100%', color: '#059669', bg: 'linear-gradient(90deg, #059669, #34d399)' }
    if (level === 'moderate') return { width: '66%', color: '#d97706', bg: 'linear-gradient(90deg, #d97706, #fbbf24)' }
    return { width: '33%', color: '#3b82f6', bg: 'linear-gradient(90deg, #3b82f6, #60a5fa)' }
  }

  const nutrients = [
    { name: 'Nitrogen (N)', purpose: 'Leaf Growth', level: nitrogen_level },
    { name: 'Phosphorus (P)', purpose: 'Roots & Flowers', level: phosphorus_level },
    { name: 'Potassium (K)', purpose: 'Overall Health', level: potassium_level }
  ]

  return (
    <div className="space-y-6">
      {/* NPK Ratio Hero */}
      <motion.div
        initial={{ opacity: 0, scale: 0.98 }}
        animate={{ opacity: 1, scale: 1 }}
        className="text-center p-6 rounded-2xl relative overflow-hidden"
        style={{ background: 'linear-gradient(135deg, #059669, #047857, #538a5d)' }}
      >
        <div className="absolute inset-0 opacity-10"
          style={{ backgroundImage: 'radial-gradient(circle at 20% 50%, rgba(255,255,255,0.3) 0%, transparent 50%)' }} />
        <div className="relative">
          <div className="section-icon mx-auto mb-3" style={{ background: 'rgba(255,255,255,0.2)' }}>
            <FlaskConical size={18} className="text-white" />
          </div>
          <p className="text-xs text-white/70 mb-1 m-0 uppercase tracking-wider font-medium">NPK Ratio</p>
          <p className="text-4xl font-bold text-white m-0 mb-1" style={{ fontFamily: "'Playfair Display', serif" }}>{npk_ratio}</p>
          <p className="text-xs text-white/60 m-0">Nitrogen - Phosphorus - Potassium</p>
        </div>
      </motion.div>

      {/* Nutrient Levels */}
      <div>
        <div className="section-header">
          <div className="section-icon" style={{ background: 'linear-gradient(135deg, #ecfdf5, #d1fae5)' }}>
            <Beaker size={16} className="text-primary-600" />
          </div>
          <h4 className="text-sm font-semibold text-earth-900 m-0">Nutrient Requirements</h4>
        </div>

        <div className="space-y-4">
          {nutrients.map((nutrient, index) => {
            const data = getNutrientData(nutrient.level)
            return (
              <motion.div
                key={nutrient.name}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.1 * index }}
              >
                <div className="flex justify-between items-baseline mb-2">
                  <div>
                    <span className="text-sm font-medium text-earth-800">{nutrient.name}</span>
                    <span className="text-xs text-earth-500 ml-2">- {nutrient.purpose}</span>
                  </div>
                  <span className="text-xs font-semibold capitalize" style={{ color: data.color }}>
                    {nutrient.level}
                  </span>
                </div>
                <div className="nutrient-bar">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: data.width }}
                    transition={{ duration: 0.8, delay: 0.2 + 0.1 * index, ease: [0.16, 1, 0.3, 1] }}
                    className="nutrient-fill"
                    style={{ background: data.bg }}
                  />
                </div>
              </motion.div>
            )
          })}
        </div>
      </div>

      {/* Application Schedule */}
      <div>
        <div className="section-header">
          <div className="section-icon" style={{ background: 'linear-gradient(135deg, #fef3c7, #fde68a)' }}>
            <Calendar size={16} className="text-amber-600" />
          </div>
          <h4 className="text-sm font-semibold text-earth-900 m-0">Application Schedule</h4>
        </div>

        <div className="p-4 rounded-xl" style={{ background: 'linear-gradient(135deg, #fffbeb, rgba(254,243,199,0.3))', border: '1px solid #fde68a' }}>
          <p className="text-sm font-medium text-earth-800 m-0">{application_frequency}</p>
        </div>
      </div>

      {/* Fertilizer Options */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        {/* Organic */}
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="p-5 rounded-2xl"
          style={{ background: 'linear-gradient(135deg, #ecfdf5, rgba(209,250,229,0.3))', border: '1px solid #a7f3d0' }}
        >
          <div className="flex items-center gap-2 mb-3">
            <LeafIcon size={16} className="text-primary-600" />
            <h4 className="text-sm font-semibold text-primary-700 m-0">Organic Options</h4>
          </div>
          <div className="space-y-2">
            {organic_options.map((option, index) => (
              <div key={index} className="flex items-start gap-2">
                <div className="flex-shrink-0 w-1.5 h-1.5 rounded-full bg-primary-500 mt-2" />
                <p className="text-sm text-earth-700 m-0">{option}</p>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Synthetic */}
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
          className="p-5 rounded-2xl"
          style={{ background: 'linear-gradient(135deg, #eff6ff, rgba(219,234,254,0.3))', border: '1px solid #bfdbfe' }}
        >
          <div className="flex items-center gap-2 mb-3">
            <FlaskConical size={16} className="text-blue-600" />
            <h4 className="text-sm font-semibold text-blue-700 m-0">Synthetic Options</h4>
          </div>
          <div className="space-y-2">
            {synthetic_options.map((option, index) => (
              <div key={index} className="flex items-start gap-2">
                <div className="flex-shrink-0 w-1.5 h-1.5 rounded-full bg-blue-500 mt-2" />
                <p className="text-sm text-earth-700 m-0">{option}</p>
              </div>
            ))}
          </div>
        </motion.div>
      </div>

      {/* Special Notes */}
      {special_notes && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.5 }}
          className="info-box info-box-warning"
        >
          <p className="text-sm m-0">
            <strong>Important:</strong> {special_notes}
          </p>
        </motion.div>
      )}
    </div>
  )
}

export default FertilizerPlan
