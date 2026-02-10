import { motion } from 'framer-motion'
import { CheckCircle, AlertTriangle, XCircle, Activity, ShieldCheck, Stethoscope } from 'lucide-react'

const HealthReport = ({ healthStatus, diseaseName, confidence }) => {
  const getHealthInfo = () => {
    if (healthStatus === 'healthy') {
      return {
        icon: CheckCircle,
        iconBg: 'linear-gradient(135deg, #d1fae5, #a7f3d0)',
        iconColor: '#059669',
        statusBg: 'linear-gradient(135deg, #ecfdf5, #d1fae5)',
        statusBorder: '#a7f3d0',
        title: 'Plant is Healthy!',
        description: 'Your plant appears to be in good health with no visible signs of disease or stress.',
        recommendations: [
          'Continue your current care routine',
          'Monitor regularly for any changes',
          'Maintain consistent watering and light',
          'Keep leaves clean for optimal photosynthesis'
        ]
      }
    } else if (healthStatus === 'severe') {
      return {
        icon: XCircle,
        iconBg: 'linear-gradient(135deg, #fee2e2, #fecaca)',
        iconColor: '#dc2626',
        statusBg: 'linear-gradient(135deg, #fef2f2, #fee2e2)',
        statusBorder: '#fecaca',
        title: 'Severe Disease Detected',
        description: `Your plant shows signs of ${diseaseName || 'disease'}. Immediate action is recommended.`,
        recommendations: [
          'Remove and destroy all affected leaves immediately',
          'Isolate from other plants to prevent spread',
          'Apply appropriate fungicide or treatment',
          'Improve air circulation around the plant',
          'Reduce watering and ensure good drainage',
          'Consider consulting a plant specialist'
        ]
      }
    }
    return {
      icon: AlertTriangle,
      iconBg: 'linear-gradient(135deg, #fef3c7, #fde68a)',
      iconColor: '#d97706',
      statusBg: 'linear-gradient(135deg, #fffbeb, #fef3c7)',
      statusBorder: '#fde68a',
      title: 'Mild Disease Detected',
      description: `Your plant shows early signs of ${diseaseName || 'disease'}. Treatment recommended within the next week.`,
      recommendations: [
        'Remove affected leaves to prevent spread',
        'Apply organic or chemical treatment',
        'Monitor closely for symptom progression',
        'Avoid overhead watering',
        'Improve air circulation',
        'Maintain good garden hygiene'
      ]
    }
  }

  const healthInfo = getHealthInfo()
  const Icon = healthInfo.icon

  const confidenceLabel = confidence >= 0.9 ? 'Very High' :
    confidence >= 0.75 ? 'High' :
    confidence >= 0.6 ? 'Medium' : 'Low'

  return (
    <div className="space-y-6">
      {/* Status Banner */}
      <motion.div
        initial={{ opacity: 0, scale: 0.98 }}
        animate={{ opacity: 1, scale: 1 }}
        className="flex items-start gap-4 p-5 rounded-2xl"
        style={{ background: healthInfo.statusBg, border: `1px solid ${healthInfo.statusBorder}` }}
      >
        <div className="flex-shrink-0 w-12 h-12 rounded-xl flex items-center justify-center"
          style={{ background: healthInfo.iconBg }}>
          <Icon size={24} style={{ color: healthInfo.iconColor }} />
        </div>
        <div>
          <h3 className="text-lg font-bold m-0 mb-1" style={{ color: healthInfo.iconColor, fontFamily: "'Playfair Display', serif" }}>
            {healthInfo.title}
          </h3>
          <p className="text-sm m-0 leading-relaxed" style={{ color: healthInfo.iconColor, opacity: 0.8 }}>
            {healthInfo.description}
          </p>
        </div>
      </motion.div>

      {/* Confidence Meter */}
      <div className="p-5 rounded-2xl bg-white" style={{ border: '1px solid rgba(0,0,0,0.04)' }}>
        <div className="section-header mb-4">
          <div className="section-icon" style={{ background: 'linear-gradient(135deg, #eff6ff, #dbeafe)' }}>
            <Activity size={16} className="text-blue-600" />
          </div>
          <div>
            <h4 className="text-sm font-semibold text-earth-900 m-0">Confidence Level</h4>
            <p className="text-xs text-earth-500 m-0">{confidenceLabel} confidence in identification</p>
          </div>
        </div>

        <div className="flex items-center gap-4">
          <div className="flex-1 nutrient-bar">
            <motion.div
              initial={{ width: 0 }}
              animate={{ width: `${confidence * 100}%` }}
              transition={{ duration: 1, delay: 0.3, ease: [0.16, 1, 0.3, 1] }}
              className="nutrient-fill"
              style={{ background: healthInfo.iconColor }}
            />
          </div>
          <span className="text-sm font-bold" style={{ color: healthInfo.iconColor, minWidth: '4rem', textAlign: 'right' }}>
            {(confidence * 100).toFixed(1)}%
          </span>
        </div>
      </div>

      {/* Recommendations */}
      <div>
        <div className="section-header">
          <div className="section-icon" style={{ background: 'linear-gradient(135deg, #d1fae5, #e2ede3)' }}>
            <Stethoscope size={16} className="text-primary-600" />
          </div>
          <h4 className="text-sm font-semibold text-earth-900 m-0">
            {healthStatus === 'healthy' ? 'Maintenance Tips' : 'Treatment Plan'}
          </h4>
        </div>

        <div className="space-y-2.5">
          {healthInfo.recommendations.map((rec, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.1 * index }}
              className="flex items-start gap-3 p-3 rounded-xl"
              style={{ background: 'rgba(0,0,0,0.015)' }}
            >
              <div className="flex-shrink-0 w-6 h-6 rounded-full flex items-center justify-center text-xs font-bold text-white mt-0.5"
                style={{ background: healthInfo.iconColor, opacity: 0.8 }}>
                {index + 1}
              </div>
              <p className="text-sm text-earth-700 m-0 leading-relaxed">{rec}</p>
            </motion.div>
          ))}
        </div>
      </div>

      {/* Professional Advice Note */}
      {healthStatus !== 'healthy' && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.5 }}
          className="info-box info-box-blue flex items-start gap-3"
        >
          <ShieldCheck size={16} className="mt-0.5 flex-shrink-0" />
          <p className="text-sm m-0">
            <strong>Note:</strong> For severe cases, consult with a local nursery or plant specialist for professional advice.
          </p>
        </motion.div>
      )}
    </div>
  )
}

export default HealthReport
