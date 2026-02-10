import { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Leaf, History, Sparkles, Wifi, WifiOff, Camera, TrendingUp, Shield, Zap } from 'lucide-react'
import ImageUploader from './components/ImageUploader'
import AnalysisResults from './components/AnalysisResults'
import HistoryView from './components/HistoryView'
import { useAnalysis, useAnalysisHistory } from './hooks/useAnalysis'
import { checkHealth, getAnalysis } from './services/api'

const pageVariants = {
  initial: { opacity: 0, y: 20 },
  animate: { opacity: 1, y: 0, transition: { duration: 0.5, ease: [0.16, 1, 0.3, 1] } },
  exit: { opacity: 0, y: -10, transition: { duration: 0.3 } }
}

const staggerContainer = {
  animate: { transition: { staggerChildren: 0.1 } }
}

const staggerItem = {
  initial: { opacity: 0, y: 20 },
  animate: { opacity: 1, y: 0, transition: { duration: 0.5, ease: [0.16, 1, 0.3, 1] } }
}

function App() {
  const [view, setView] = useState('upload')
  const [apiStatus, setApiStatus] = useState('checking')
  const { loading, error, progress, result, analyze, reset, loadResult } = useAnalysis()
  const { history, fetchHistory } = useAnalysisHistory()

  useEffect(() => {
    checkHealth()
      .then(() => setApiStatus('healthy'))
      .catch(() => setApiStatus('error'))
  }, [])

  const handleImageUpload = async (file) => {
    try {
      await analyze(file)
      setView('results')
    } catch (err) {
      console.error('Analysis failed:', err)
    }
  }

  const handleNewAnalysis = () => {
    reset()
    setView('upload')
  }

  const handleViewHistory = async () => {
    try {
      await fetchHistory()
      setView('history')
    } catch (err) {
      console.error('Failed to fetch history:', err)
    }
  }

  const handleViewResult = async (analysis) => {
    try {
      // Fetch full analysis details by ID
      const fullAnalysis = await getAnalysis(analysis.id)
      loadResult(fullAnalysis)
      setView('results')
    } catch (err) {
      console.error('Failed to fetch analysis details:', err)
    }
  }

  const features = [
    {
      icon: Camera,
      title: 'Instant Identification',
      description: 'Snap a photo and identify any plant species in seconds with AI',
      gradient: 'from-primary-500 to-sage-500'
    },
    {
      icon: Shield,
      title: 'Disease Detection',
      description: 'Early detection of plant diseases with treatment recommendations',
      gradient: 'from-primary-500 to-primary-700'
    },
    {
      icon: TrendingUp,
      title: 'Care Guidance',
      description: 'Personalized soil, fertilizer, and care task recommendations',
      gradient: 'from-sage-500 to-primary-600'
    }
  ]

  return (
    <div className="min-h-screen flex flex-col relative">
      {/* Ambient background */}
      <div className="fixed inset-0 overflow-hidden pointer-events-none" style={{ zIndex: 0 }}>
        <div className="absolute -top-40 -right-40 w-[500px] h-[500px] rounded-full opacity-30"
          style={{ background: 'radial-gradient(circle, rgba(16,185,129,0.12) 0%, transparent 70%)' }} />
        <div className="absolute top-1/3 -left-40 w-[600px] h-[600px] rounded-full opacity-20"
          style={{ background: 'radial-gradient(circle, rgba(83,138,93,0.15) 0%, transparent 70%)' }} />
        <div className="absolute bottom-0 right-1/4 w-[400px] h-[400px] rounded-full opacity-20"
          style={{ background: 'radial-gradient(circle, rgba(184,158,116,0.12) 0%, transparent 70%)' }} />
        {/* Subtle grid pattern */}
        <div className="absolute inset-0 opacity-[0.015]"
          style={{ backgroundImage: 'radial-gradient(circle at 1px 1px, #000 1px, transparent 0)', backgroundSize: '40px 40px' }} />
      </div>

      {/* Header */}
      <motion.header
        initial={{ y: -20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
        className="relative glass border-b border-white/30 sticky top-0 z-40"
      >
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3.5">
              <motion.div
                whileHover={{ rotate: [0, -10, 10, 0], scale: 1.05 }}
                transition={{ duration: 0.5 }}
                className="p-2.5 rounded-2xl"
                style={{ background: 'linear-gradient(135deg, #059669, #538a5d)' }}
              >
                <Leaf className="text-white" size={26} />
              </motion.div>
              <div>
                <h1 className="text-2xl font-bold text-gradient leading-tight" style={{ fontFamily: "'Playfair Display', serif" }}>
                  Plant Doctor
                </h1>
                <p className="text-earth-600 text-xs flex items-center gap-1.5 mt-0.5">
                  <Sparkles size={11} className="text-primary-500" />
                  AI-powered plant health analysis
                </p>
              </div>
            </div>

            {/* API Status Indicator */}
            <motion.div
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{ opacity: 1, scale: 1 }}
              className="flex items-center gap-2"
            >
              {apiStatus === 'healthy' ? (
                <span className="badge badge-success text-xs">
                  <Wifi size={12} /> Connected
                </span>
              ) : apiStatus === 'error' ? (
                <span className="badge badge-danger text-xs">
                  <WifiOff size={12} /> Offline
                </span>
              ) : (
                <span className="badge badge-neutral text-xs">
                  <span className="inline-block w-2 h-2 rounded-full bg-earth-400 animate-pulse-slow" /> Connecting...
                </span>
              )}
            </motion.div>
          </div>
        </div>
      </motion.header>

      {/* Main Content */}
      <main className="relative flex-1 max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8 w-full" style={{ zIndex: 1 }}>
        {/* API Error Banner */}
        <AnimatePresence>
          {apiStatus === 'error' && (
            <motion.div
              initial={{ opacity: 0, y: -10, height: 0 }}
              animate={{ opacity: 1, y: 0, height: 'auto' }}
              exit={{ opacity: 0, y: -10, height: 0 }}
              className="mb-6 info-box info-box-danger flex items-start gap-3"
            >
              <WifiOff size={18} className="mt-0.5 flex-shrink-0" />
              <div>
                <p className="font-semibold text-sm">Cannot connect to backend server</p>
                <p className="text-sm opacity-80 mt-0.5">
                  Make sure the FastAPI server is running on http://localhost:8000
                </p>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Navigation */}
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="mb-8"
        >
          <div className="tab-list inline-flex">
            <button
              className={`tab-trigger ${view === 'upload' ? 'tab-trigger-active' : ''}`}
              onClick={() => setView('upload')}
            >
              <Leaf size={16} />
              New Analysis
            </button>
            <button
              className={`tab-trigger ${view === 'history' ? 'tab-trigger-active' : ''}`}
              onClick={handleViewHistory}
            >
              <History size={16} />
              History
            </button>
          </div>
        </motion.div>

        {/* Page Content */}
        <AnimatePresence mode="wait">
          {/* Upload View */}
          {view === 'upload' && (
            <motion.div
              key="upload"
              variants={pageVariants}
              initial="initial"
              animate="animate"
              exit="exit"
            >
              <motion.div variants={staggerContainer} initial="initial" animate="animate" className="space-y-8">
                <motion.div variants={staggerItem}>
                  <ImageUploader
                    onImageSelected={handleImageUpload}
                    loading={loading}
                    progress={progress}
                    error={error}
                  />
                </motion.div>

                {!loading && (
                  <>
                    {/* Feature Cards */}
                    <motion.div variants={staggerItem}>
                      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
                        {features.map((feature, index) => {
                          const Icon = feature.icon
                          return (
                            <motion.div
                              key={feature.title}
                              whileHover={{ y: -4, scale: 1.02 }}
                              transition={{ type: 'spring', stiffness: 300 }}
                              className="card-elevated group cursor-default"
                            >
                              <div className={`section-icon bg-gradient-to-br ${feature.gradient} mb-4`}>
                                <Icon size={18} className="text-white" />
                              </div>
                              <h4 className="text-base font-semibold text-earth-900 mb-2">
                                {feature.title}
                              </h4>
                              <p className="text-sm text-earth-600 leading-relaxed">
                                {feature.description}
                              </p>
                            </motion.div>
                          )
                        })}
                      </div>
                    </motion.div>

                    {/* How it works */}
                    <motion.div variants={staggerItem}>
                      <div className="plant-card relative overflow-hidden">
                        <div className="absolute top-4 right-4 text-5xl opacity-[0.06] select-none">
                          <Leaf size={80} />
                        </div>

                        <div className="relative">
                          <div className="flex items-center gap-3 mb-6">
                            <div className="section-icon bg-primary-100">
                              <Zap size={18} className="text-primary-600" />
                            </div>
                            <h3 className="text-xl font-semibold text-earth-900 m-0">How it works</h3>
                          </div>

                          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                            {[
                              { step: '1', title: 'Upload Photo', desc: 'Take or upload a clear photo of your plant' },
                              { step: '2', title: 'AI Analysis', desc: 'Our AI identifies species and detects health issues' },
                              { step: '3', title: 'Get Results', desc: 'Receive soil, fertilizer, and care recommendations' }
                            ].map((item) => (
                              <div key={item.step} className="flex items-start gap-3">
                                <span className="flex-shrink-0 flex items-center justify-center w-8 h-8 rounded-full text-sm font-bold text-white"
                                  style={{ background: 'linear-gradient(135deg, #059669, #538a5d)' }}>
                                  {item.step}
                                </span>
                                <div>
                                  <p className="font-semibold text-earth-900 text-sm mb-1">{item.title}</p>
                                  <p className="text-sm text-earth-600 leading-relaxed">{item.desc}</p>
                                </div>
                              </div>
                            ))}
                          </div>

                          <div className="mt-6 info-box info-box-primary">
                            <p className="text-sm m-0">
                              <strong>Pro Tip:</strong> For best results, take photos in natural light with the plant in focus. Include both leaves and stems for more accurate identification.
                            </p>
                          </div>
                        </div>
                      </div>
                    </motion.div>
                  </>
                )}
              </motion.div>
            </motion.div>
          )}

          {/* Results View */}
          {view === 'results' && result && (
            <motion.div
              key="results"
              variants={pageVariants}
              initial="initial"
              animate="animate"
              exit="exit"
            >
              <AnalysisResults result={result} onNewAnalysis={handleNewAnalysis} />
            </motion.div>
          )}

          {/* History View */}
          {view === 'history' && (
            <motion.div
              key="history"
              variants={pageVariants}
              initial="initial"
              animate="animate"
              exit="exit"
            >
              <HistoryView
                history={history}
                onViewResult={handleViewResult}
                onNewAnalysis={handleNewAnalysis}
              />
            </motion.div>
          )}
        </AnimatePresence>
      </main>

      {/* Footer */}
      <footer className="relative glass border-t border-white/20 mt-auto" style={{ zIndex: 1 }}>
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex flex-col sm:flex-row items-center justify-between gap-4">
            <div className="flex items-center gap-2 text-sm text-earth-600">
              <Leaf size={14} className="text-primary-500" />
              <span className="font-medium">Plant Doctor</span>
              <span className="text-earth-300">|</span>
              <span>AI-powered plant health analysis</span>
            </div>
            <p className="text-xs text-earth-400">
              &copy; 2026 Plant Doctor. Built with Plant.id API &amp; React.
            </p>
          </div>
        </div>
      </footer>
    </div>
  )
}

export default App
