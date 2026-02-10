import { motion } from 'framer-motion'
import {
  CheckCircle, AlertTriangle, XCircle,
  Clock, TrendingUp, Leaf, Plus
} from 'lucide-react'

const HistoryView = ({ history, onViewResult, onNewAnalysis }) => {
  if (!history || history.length === 0) {
    return (
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="card-elevated text-center py-16"
      >
        <motion.div
          initial={{ scale: 0 }}
          animate={{ scale: 1 }}
          transition={{ type: 'spring', delay: 0.2 }}
          className="mx-auto w-20 h-20 rounded-2xl flex items-center justify-center mb-6"
          style={{ background: 'linear-gradient(135deg, #f5f0e8, #e8ddc8)' }}
        >
          <Clock size={32} className="text-earth-400" />
        </motion.div>
        <h2 className="text-xl font-bold text-earth-700 mb-2">No Analysis History</h2>
        <p className="text-sm text-earth-500 mb-6 max-w-sm mx-auto">
          Upload your first plant image to start building your plant health history.
        </p>
        <motion.button
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          onClick={onNewAnalysis}
          className="btn-primary inline-flex items-center gap-2"
        >
          <Plus size={18} />
          Analyze First Plant
        </motion.button>
      </motion.div>
    )
  }

  const getHealthIcon = (status) => {
    if (status === 'healthy') return <CheckCircle size={18} className="text-primary-600" />
    if (status === 'severe') return <XCircle size={18} className="text-red-600" />
    return <AlertTriangle size={18} className="text-amber-600" />
  }

  const getHealthBadge = (status) => {
    if (status === 'healthy') return 'badge badge-success'
    if (status === 'severe') return 'badge badge-danger'
    return 'badge badge-warning'
  }

  const formatDate = (timestamp) => {
    return new Intl.DateTimeFormat('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    }).format(new Date(timestamp))
  }

  const healthyCount = history.filter(h => h.health_status === 'healthy').length

  return (
    <div className="space-y-6">
      {/* Stats Header */}
      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        className="card-elevated"
      >
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <div>
            <h2 className="text-xl font-bold text-earth-900 m-0">Analysis History</h2>
            <p className="text-sm text-earth-500 mt-1 m-0">
              {history.length} {history.length === 1 ? 'analysis' : 'analyses'} total
            </p>
          </div>
          <div className="flex items-center gap-4">
            <div className="stat-card py-3 px-5">
              <div className="flex items-center gap-2">
                <TrendingUp size={16} className="text-primary-500" />
                <div className="text-left">
                  <p className="text-xs text-earth-500 m-0">Healthy</p>
                  <p className="text-lg font-bold text-primary-600 m-0">{healthyCount}</p>
                </div>
              </div>
            </div>
            <div className="stat-card py-3 px-5">
              <div className="flex items-center gap-2">
                <Leaf size={16} className="text-earth-400" />
                <div className="text-left">
                  <p className="text-xs text-earth-500 m-0">Total</p>
                  <p className="text-lg font-bold text-earth-800 m-0">{history.length}</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </motion.div>

      {/* History Items */}
      <div className="space-y-3">
        {history.map((item, index) => (
          <motion.div
            key={item.id}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.05 * index }}
            whileHover={{ y: -2 }}
            className="history-card"
            onClick={() => onViewResult(item)}
          >
            <div className="flex items-start justify-between gap-4">
              <div className="flex items-start gap-3 flex-1 min-w-0">
                {getHealthIcon(item.health_status)}
                <div className="min-w-0">
                  <h3 className="text-base font-semibold text-earth-900 m-0 truncate" style={{ fontFamily: "'Playfair Display', serif" }}>
                    {item.common_name || item.plant_species}
                  </h3>
                  {item.common_name && item.plant_species !== item.common_name && (
                    <p className="text-xs text-earth-500 m-0 mt-0.5 italic truncate">{item.plant_species}</p>
                  )}
                  <div className="flex items-center gap-2 mt-2 flex-wrap">
                    <span className={getHealthBadge(item.health_status)}>
                      {item.health_status === 'healthy' ? 'Healthy' :
                       item.health_status === 'severe' ? 'Severe' : 'Mild'}
                    </span>
                    {item.confidence_score && (
                      <span className="badge badge-info">
                        {(item.confidence_score * 100).toFixed(0)}%
                      </span>
                    )}
                  </div>
                </div>
              </div>
              <span className="text-xs text-earth-400 whitespace-nowrap flex-shrink-0 mt-1">
                {formatDate(item.timestamp)}
              </span>
            </div>
          </motion.div>
        ))}
      </div>
    </div>
  )
}

export default HistoryView
