import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  ClipboardCheck, CheckCircle2, Circle, Clock, Heart, AlertTriangle,
  Package, ShieldAlert, Calendar, TrendingUp, Sparkles, ChevronDown, ChevronUp
} from 'lucide-react'
import { updateTreatmentStep } from '../services/api'
import RecoveryTimeline from './RecoveryTimeline'

const TreatmentPlan = ({ treatmentPlan, onUpdate }) => {
  const [expandedSteps, setExpandedSteps] = useState(new Set([1])) // First step expanded by default
  const [updatingStep, setUpdatingStep] = useState(null)
  const [activeSubTab, setActiveSubTab] = useState('steps') // 'steps' or 'timeline'

  if (!treatmentPlan) {
    return (
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        className="text-center py-12"
      >
        <div className="mx-auto w-16 h-16 rounded-2xl bg-earth-100 flex items-center justify-center mb-4">
          <Heart className="text-earth-400" size={28} />
        </div>
        <h3 className="text-lg font-semibold text-earth-900 mb-2">
          No Treatment Needed
        </h3>
        <p className="text-sm text-earth-600">
          Your plant is healthy! Keep following the care recommendations to maintain its health.
        </p>
      </motion.div>
    )
  }

  const {
    id,
    disease_name,
    disease_category,
    severity,
    can_be_saved,
    expected_recovery_time,
    treatment_duration_days,
    prognosis_notes,
    progress_percentage,
    next_action_description,
    steps = []
  } = treatmentPlan

  const toggleStep = (stepNumber) => {
    const newExpanded = new Set(expandedSteps)
    if (newExpanded.has(stepNumber)) {
      newExpanded.delete(stepNumber)
    } else {
      newExpanded.add(stepNumber)
    }
    setExpandedSteps(newExpanded)
  }

  const handleStepToggle = async (stepNumber, currentStatus) => {
    setUpdatingStep(stepNumber)
    try {
      const updatedPlan = await updateTreatmentStep(
        id,
        stepNumber,
        !currentStatus
      )
      if (onUpdate) {
        onUpdate(updatedPlan)
      }
    } catch (error) {
      console.error('Failed to update step:', error)
      alert('Failed to update treatment step. Please try again.')
    } finally {
      setUpdatingStep(null)
    }
  }

  const getSeverityColor = () => {
    switch (severity) {
      case 'severe': return 'text-red-600'
      case 'moderate': return 'text-orange-600'
      case 'mild': return 'text-yellow-600'
      default: return 'text-earth-600'
    }
  }

  const getSeverityBg = () => {
    switch (severity) {
      case 'severe': return 'bg-red-100 border-red-200'
      case 'moderate': return 'bg-orange-100 border-orange-200'
      case 'mild': return 'bg-yellow-100 border-yellow-200'
      default: return 'bg-earth-100 border-earth-200'
    }
  }

  const completedSteps = steps.filter(s => s.is_completed).length
  const totalSteps = steps.length

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="space-y-6"
    >
      {/* Disease Overview */}
      <div className="plant-card">
        <div className="flex items-start justify-between mb-6">
          <div className="flex-1">
            <div className="flex items-center gap-3 mb-3">
              <div className={`section-icon ${getSeverityBg()}`}>
                <ClipboardCheck size={18} className={getSeverityColor()} />
              </div>
              <div>
                <h3 className="text-xl font-bold text-earth-900 m-0">
                  Treatment Plan
                </h3>
                <p className="text-sm text-earth-600 capitalize">
                  {disease_category} Disease • {severity} severity
                </p>
              </div>
            </div>
            <h4 className="text-lg font-semibold text-earth-800 mb-2">
              {disease_name}
            </h4>
          </div>

          {can_be_saved ? (
            <span className="badge badge-success flex-shrink-0">
              <Heart size={14} />
              Can be saved
            </span>
          ) : (
            <span className="badge badge-danger flex-shrink-0">
              <AlertTriangle size={14} />
              Critical
            </span>
          )}
        </div>

        {/* Progress Bar */}
        <div className="mb-6">
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm font-medium text-earth-700">
              Treatment Progress
            </span>
            <span className="text-sm font-bold text-primary-600">
              {completedSteps}/{totalSteps} steps • {Math.round(progress_percentage)}%
            </span>
          </div>
          <div className="h-2.5 bg-earth-100 rounded-full overflow-hidden">
            <motion.div
              initial={{ width: 0 }}
              animate={{ width: `${progress_percentage}%` }}
              transition={{ duration: 1, ease: 'easeOut' }}
              className="h-full bg-gradient-to-r from-primary-500 to-primary-600 rounded-full"
            />
          </div>
        </div>

        {/* Key Info Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="flex items-start gap-3 p-3 rounded-xl bg-earth-50">
            <Clock className="text-primary-600 flex-shrink-0 mt-0.5" size={18} />
            <div>
              <p className="text-xs font-medium text-earth-600 mb-0.5">Recovery Time</p>
              <p className="text-sm font-semibold text-earth-900">{expected_recovery_time}</p>
            </div>
          </div>

          <div className="flex items-start gap-3 p-3 rounded-xl bg-earth-50">
            <Calendar className="text-primary-600 flex-shrink-0 mt-0.5" size={18} />
            <div>
              <p className="text-xs font-medium text-earth-600 mb-0.5">Treatment Duration</p>
              <p className="text-sm font-semibold text-earth-900">{treatment_duration_days} days</p>
            </div>
          </div>
        </div>

        {/* Prognosis */}
        <div className="mt-4 info-box info-box-primary">
          <div className="flex items-start gap-2">
            <TrendingUp size={16} className="flex-shrink-0 mt-0.5" />
            <div>
              <p className="text-sm font-medium mb-1">Prognosis</p>
              <p className="text-sm opacity-90">{prognosis_notes}</p>
            </div>
          </div>
        </div>

        {/* Next Action */}
        {next_action_description && (
          <div className="mt-4 info-box info-box-warning">
            <div className="flex items-start gap-2">
              <Sparkles size={16} className="flex-shrink-0 mt-0.5" />
              <div>
                <p className="text-sm font-medium mb-1">Next Action</p>
                <p className="text-sm opacity-90">{next_action_description}</p>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Sub-navigation Tabs */}
      <div className="tab-list">
        <button
          onClick={() => setActiveSubTab('steps')}
          className={`tab-trigger ${activeSubTab === 'steps' ? 'tab-trigger-active' : ''}`}
        >
          <ClipboardCheck size={16} />
          Treatment Steps
        </button>
        <button
          onClick={() => setActiveSubTab('timeline')}
          className={`tab-trigger ${activeSubTab === 'timeline' ? 'tab-trigger-active' : ''}`}
        >
          <TrendingUp size={16} />
          Recovery Timeline
        </button>
      </div>

      {/* Conditional Content */}
      {activeSubTab === 'steps' ? (
        <div className="space-y-3">
          <AnimatePresence initial={false}>
            {steps.map((step, index) => {
            const isExpanded = expandedSteps.has(step.step_number)
            const isUpdating = updatingStep === step.step_number

            return (
              <motion.div
                key={step.step_number}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.05 }}
                className={`plant-card ${step.is_completed ? 'opacity-75' : ''}`}
              >
                {/* Step Header */}
                <div className="flex items-start gap-4">
                  {/* Checkbox */}
                  <button
                    onClick={() => handleStepToggle(step.step_number, step.is_completed)}
                    disabled={isUpdating}
                    className={`flex-shrink-0 mt-1 w-6 h-6 rounded-lg border-2 flex items-center justify-center transition-all ${
                      step.is_completed
                        ? 'bg-primary-500 border-primary-500'
                        : 'bg-white border-earth-300 hover:border-primary-400'
                    } ${isUpdating ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}`}
                  >
                    {isUpdating ? (
                      <div className="w-3 h-3 border-2 border-white border-t-transparent rounded-full animate-spin" />
                    ) : step.is_completed ? (
                      <CheckCircle2 size={16} className="text-white" />
                    ) : (
                      <Circle size={14} className="text-earth-300" />
                    )}
                  </button>

                  {/* Step Content */}
                  <div className="flex-1 min-w-0">
                    <div className="flex items-start justify-between gap-3 mb-2">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-1">
                          <span className="inline-flex items-center justify-center w-6 h-6 rounded-full text-xs font-bold text-white bg-gradient-to-br from-primary-500 to-primary-600">
                            {step.step_number}
                          </span>
                          <h5 className={`text-sm font-semibold ${
                            step.is_completed ? 'text-earth-600 line-through' : 'text-earth-900'
                          }`}>
                            {step.title}
                          </h5>
                        </div>
                        <p className="text-sm text-earth-600 leading-relaxed">
                          {step.description}
                        </p>
                      </div>

                      <button
                        onClick={() => toggleStep(step.step_number)}
                        className="btn-ghost p-2 flex-shrink-0"
                      >
                        {isExpanded ? (
                          <ChevronUp size={18} />
                        ) : (
                          <ChevronDown size={18} />
                        )}
                      </button>
                    </div>

                    {/* Timing */}
                    {step.timing_description && (
                      <div className="flex items-center gap-2 text-sm text-earth-600 mb-3">
                        <Clock size={14} />
                        <span>{step.timing_description}</span>
                      </div>
                    )}

                    {/* Expanded Details */}
                    <AnimatePresence>
                      {isExpanded && (
                        <motion.div
                          initial={{ height: 0, opacity: 0 }}
                          animate={{ height: 'auto', opacity: 1 }}
                          exit={{ height: 0, opacity: 0 }}
                          transition={{ duration: 0.2 }}
                          className="overflow-hidden"
                        >
                          <div className="pt-3 border-t border-earth-200 space-y-4">
                            {/* Detailed Method */}
                            {step.specific_method && (
                              <div>
                                <p className="text-xs font-semibold text-earth-700 uppercase tracking-wide mb-2">
                                  Detailed Instructions
                                </p>
                                <p className="text-sm text-earth-700 leading-relaxed whitespace-pre-line">
                                  {step.specific_method}
                                </p>
                              </div>
                            )}

                            {/* Checklist */}
                            {step.checklist_items && step.checklist_items.length > 0 && (
                              <div>
                                <p className="text-xs font-semibold text-earth-700 uppercase tracking-wide mb-2">
                                  Checklist
                                </p>
                                <ul className="space-y-2">
                                  {step.checklist_items.map((item, idx) => (
                                    <li key={idx} className="flex items-start gap-2 text-sm text-earth-700">
                                      <CheckCircle2 size={16} className="text-primary-500 flex-shrink-0 mt-0.5" />
                                      <span>{item}</span>
                                    </li>
                                  ))}
                                </ul>
                              </div>
                            )}

                            {/* Products Needed */}
                            {step.products_needed && step.products_needed.length > 0 && (
                              <div>
                                <p className="text-xs font-semibold text-earth-700 uppercase tracking-wide mb-2">
                                  Products Needed
                                </p>
                                <div className="flex flex-wrap gap-2">
                                  {step.products_needed.map((product, idx) => (
                                    <span
                                      key={idx}
                                      className={`badge ${
                                        product.optional ? 'badge-neutral' : 'badge-info'
                                      }`}
                                    >
                                      <Package size={12} />
                                      {product.name}
                                      {product.optional && ' (optional)'}
                                    </span>
                                  ))}
                                </div>
                              </div>
                            )}

                            {/* Warnings */}
                            {step.warnings && step.warnings.length > 0 && (
                              <div className="info-box info-box-warning">
                                <div className="flex items-start gap-2">
                                  <ShieldAlert size={16} className="flex-shrink-0 mt-0.5" />
                                  <div>
                                    <p className="text-sm font-medium mb-1">Important Warnings</p>
                                    <ul className="space-y-1">
                                      {step.warnings.map((warning, idx) => (
                                        <li key={idx} className="text-sm opacity-90">
                                          • {warning}
                                        </li>
                                      ))}
                                    </ul>
                                  </div>
                                </div>
                              </div>
                            )}

                            {/* Completion Info */}
                            {step.is_completed && step.completed_at && (
                              <div className="info-box info-box-success">
                                <div className="flex items-center gap-2 text-sm">
                                  <CheckCircle2 size={14} />
                                  <span>
                                    Completed on {new Date(step.completed_at).toLocaleDateString()}
                                  </span>
                                </div>
                              </div>
                            )}
                          </div>
                        </motion.div>
                      )}
                    </AnimatePresence>
                  </div>
                </div>
              </motion.div>
            )
          })}
        </AnimatePresence>
        </div>
      ) : (
        <RecoveryTimeline treatmentPlanId={id} />
      )}
    </motion.div>
  )
}

export default TreatmentPlan
