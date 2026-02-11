import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Leaf, CheckCircle, AlertTriangle, XCircle,
  ArrowLeft, Activity, Droplets, FlaskConical, ListChecks, ClipboardCheck
} from 'lucide-react'
import HealthReport from './HealthReport'
import SoilAdvice from './SoilAdvice'
import FertilizerPlan from './FertilizerPlan'
import CareTasks from './CareTasks'
import TreatmentPlan from './TreatmentPlan'

const AnalysisResults = ({ result, onNewAnalysis }) => {
  const [activeTab, setActiveTab] = useState('health')
  const [treatmentPlan, setTreatmentPlan] = useState(result?.treatment_plan || null)

  if (!result) return null

  const {
    plant_species,
    common_name,
    confidence_score,
    health_status,
    disease_name,
    soil_recommendation,
    fertilizer_recommendation,
    care_tasks
  } = result

  const handleTreatmentUpdate = (updatedPlan) => {
    setTreatmentPlan(updatedPlan)
  }

  const getHealthBadge = () => {
    if (health_status === 'healthy') {
      return (
        <span className="badge badge-success">
          <CheckCircle size={14} />
          Healthy
        </span>
      )
    } else if (health_status === 'severe') {
      return (
        <span className="badge badge-danger">
          <XCircle size={14} />
          Severe
        </span>
      )
    }
    return (
      <span className="badge badge-warning">
        <AlertTriangle size={14} />
        Needs Attention
      </span>
    )
  }

  const tabs = [
    { id: 'health', label: 'Health', icon: Activity },
    { id: 'soil', label: 'Soil', icon: Droplets },
    { id: 'fertilizer', label: 'Nutrients', icon: FlaskConical },
    { id: 'care', label: 'Care Plan', icon: ListChecks }
  ]

  // Add Treatment tab if plant is diseased
  if (health_status !== 'healthy' && disease_name) {
    tabs.push({ id: 'treatment', label: 'Treatment', icon: ClipboardCheck })
  }

  return (
    <div className="space-y-6">
      {/* Back Button */}
      <motion.button
        whileHover={{ x: -3 }}
        whileTap={{ scale: 0.98 }}
        onClick={onNewAnalysis}
        className="btn-ghost inline-flex items-center gap-2 text-sm px-3 py-2"
      >
        <ArrowLeft size={16} />
        New Analysis
      </motion.button>

      {/* Plant Identity Card */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="card-elevated relative overflow-hidden"
      >
        {/* Decorative gradient */}
        <div className="absolute top-0 left-0 right-0 h-1 rounded-t-xl"
          style={{ background: health_status === 'healthy'
            ? 'linear-gradient(90deg, #059669, #538a5d, #059669)'
            : health_status === 'severe'
            ? 'linear-gradient(90deg, #dc2626, #ef4444, #dc2626)'
            : 'linear-gradient(90deg, #f59e0b, #fbbf24, #f59e0b)'
          }}
        />

        <div className="text-center pt-4 pb-2">
          <motion.div
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            transition={{ type: 'spring', delay: 0.2, stiffness: 200 }}
            className="mx-auto w-16 h-16 rounded-2xl flex items-center justify-center mb-4"
            style={{ background: 'linear-gradient(135deg, #d1fae5, #e2ede3)' }}
          >
            <Leaf size={28} className="text-primary-600" />
          </motion.div>

          <h1 className="text-2xl font-bold text-earth-900 mb-1">
            {common_name || plant_species}
          </h1>
          {common_name && plant_species !== common_name && (
            <p className="text-sm text-earth-500 italic mb-3">{plant_species}</p>
          )}

          <div className="flex items-center justify-center gap-2 flex-wrap">
            {getHealthBadge()}
            <span className="badge badge-info">
              {(confidence_score * 100).toFixed(1)}% match
            </span>
          </div>

          {disease_name && health_status !== 'healthy' && (
            <motion.p
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="mt-3 text-sm font-medium"
              style={{ color: health_status === 'severe' ? '#dc2626' : '#d97706' }}
            >
              Detected: {disease_name}
            </motion.p>
          )}
        </div>
      </motion.div>

      {/* Tabs */}
      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
        className="card"
      >
        <div className="tab-list mb-6">
          {tabs.map(tab => {
            const Icon = tab.icon
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`tab-trigger ${activeTab === tab.id ? 'tab-trigger-active' : ''}`}
              >
                <Icon size={16} />
                <span className="hidden sm:inline">{tab.label}</span>
              </button>
            )
          })}
        </div>

        {/* Tab Content */}
        <AnimatePresence mode="wait">
          <motion.div
            key={activeTab}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            transition={{ duration: 0.3 }}
          >
            {activeTab === 'health' && (
              <HealthReport
                healthStatus={health_status}
                diseaseName={disease_name}
                confidence={confidence_score}
              />
            )}
            {activeTab === 'soil' && soil_recommendation && (
              <SoilAdvice recommendation={soil_recommendation} />
            )}
            {activeTab === 'fertilizer' && fertilizer_recommendation && (
              <FertilizerPlan recommendation={fertilizer_recommendation} />
            )}
            {activeTab === 'care' && care_tasks && (
              <CareTasks tasks={care_tasks} />
            )}
            {activeTab === 'treatment' && (
              <TreatmentPlan
                treatmentPlan={treatmentPlan}
                onUpdate={handleTreatmentUpdate}
              />
            )}
          </motion.div>
        </AnimatePresence>
      </motion.div>
    </div>
  )
}

export default AnalysisResults
