import { useCallback, useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { motion, AnimatePresence } from 'framer-motion'
import { Upload, Image as ImageIcon, X, Sparkles, Camera } from 'lucide-react'

const ImageUploader = ({ onImageSelected, loading, progress, error }) => {
  const [preview, setPreview] = useState(null)
  const [selectedFile, setSelectedFile] = useState(null)

  const onDrop = useCallback((acceptedFiles) => {
    if (acceptedFiles && acceptedFiles.length > 0) {
      const file = acceptedFiles[0]
      setSelectedFile(file)
      const reader = new FileReader()
      reader.onload = () => setPreview(reader.result)
      reader.readAsDataURL(file)
    }
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'image/*': ['.jpeg', '.jpg', '.png', '.webp'] },
    maxFiles: 1,
    disabled: loading
  })

  const handleAnalyze = () => {
    if (selectedFile && onImageSelected) {
      onImageSelected(selectedFile)
    }
  }

  const handleClear = () => {
    setPreview(null)
    setSelectedFile(null)
  }

  return (
    <div className="card">
      <div className="flex items-center gap-3 mb-6">
        <div className="section-icon bg-primary-100">
          <Camera size={18} className="text-primary-600" />
        </div>
        <div>
          <h2 className="text-xl font-bold text-earth-900 m-0">Analyze Your Plant</h2>
          <p className="text-sm text-earth-500 mt-0.5">Upload a photo for instant AI analysis</p>
        </div>
      </div>

      <AnimatePresence mode="wait">
        {/* Dropzone */}
        {!preview && !loading && (
          <motion.div
            key="dropzone"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
          >
            <div
              {...getRootProps()}
              className={`upload-zone ${isDragActive ? 'upload-zone-active' : ''}`}
            >
              <input {...getInputProps()} />
              <div className="text-center">
                <motion.div
                  animate={isDragActive ? { scale: 1.1, y: -5 } : { scale: 1, y: 0 }}
                  transition={{ type: 'spring', stiffness: 300 }}
                  className="mx-auto w-16 h-16 rounded-2xl flex items-center justify-center mb-5"
                  style={{ background: isDragActive ? 'linear-gradient(135deg, #059669, #538a5d)' : 'linear-gradient(135deg, #d1fae5, #e2ede3)' }}
                >
                  <Upload
                    className={isDragActive ? 'text-white' : 'text-primary-600'}
                    size={28}
                  />
                </motion.div>

                {isDragActive ? (
                  <motion.div
                    initial={{ scale: 0.95 }}
                    animate={{ scale: 1 }}
                  >
                    <p className="text-base font-semibold text-primary-600 mb-1">
                      Drop your image here
                    </p>
                    <p className="text-sm text-primary-500">Release to upload</p>
                  </motion.div>
                ) : (
                  <>
                    <p className="text-base font-medium text-earth-800 mb-2">
                      Drag and drop an image, or click to browse
                    </p>
                    <div className="flex items-center justify-center gap-2 text-xs text-earth-500">
                      <Sparkles size={12} className="text-primary-400" />
                      <span>JPG, PNG, WebP up to 10MB</span>
                    </div>
                  </>
                )}
              </div>
            </div>
          </motion.div>
        )}

        {/* Preview */}
        {preview && !loading && (
          <motion.div
            key="preview"
            initial={{ opacity: 0, scale: 0.98 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.98 }}
            transition={{ duration: 0.4 }}
            className="space-y-5"
          >
            <div className="relative group rounded-2xl overflow-hidden">
              <img
                src={preview}
                alt="Plant preview"
                className="w-full max-h-[420px] object-contain rounded-2xl"
                style={{ background: 'linear-gradient(135deg, #f4f7f4, #faf8f5)' }}
              />
              <motion.button
                whileHover={{ scale: 1.1 }}
                whileTap={{ scale: 0.9 }}
                onClick={handleClear}
                className="absolute top-3 right-3 bg-earth-900/70 hover:bg-earth-900/90 text-white p-2 rounded-xl backdrop-blur-sm border-none cursor-pointer"
                aria-label="Remove image"
              >
                <X size={18} />
              </motion.button>
            </div>

            <div className="flex gap-3 justify-center">
              <motion.button
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                onClick={handleAnalyze}
                className="btn-primary inline-flex items-center gap-2"
                disabled={loading}
              >
                <Sparkles size={18} />
                Analyze Plant
              </motion.button>
              <motion.button
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                onClick={handleClear}
                className="btn-secondary inline-flex items-center gap-2"
                disabled={loading}
              >
                <X size={16} />
                Remove
              </motion.button>
            </div>
          </motion.div>
        )}

        {/* Loading State */}
        {loading && (
          <motion.div
            key="loading"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="text-center py-12"
          >
            <div className="relative inline-block mb-6">
              <div className="spinner" />
              <div className="absolute inset-0 flex items-center justify-center">
                <motion.div
                  animate={{ scale: [1, 1.2, 1] }}
                  transition={{ duration: 2, repeat: Infinity }}
                >
                  <Sparkles size={16} className="text-primary-500" />
                </motion.div>
              </div>
            </div>

            <p className="text-base font-semibold text-earth-800 mb-1">
              Analyzing your plant...
            </p>
            <p className="text-sm text-earth-500 mb-6">
              Identifying species and checking health status
            </p>

            <div className="max-w-sm mx-auto">
              <div className="progress-bar mb-2">
                <motion.div
                  className="progress-fill"
                  initial={{ width: 0 }}
                  animate={{ width: `${progress}%` }}
                  transition={{ duration: 0.5 }}
                />
              </div>
              <p className="text-xs font-medium text-primary-600">
                {progress}% complete
              </p>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Error */}
      <AnimatePresence>
        {error && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className="mt-5 info-box info-box-danger flex items-start gap-3"
          >
            <X size={16} className="mt-0.5 flex-shrink-0" />
            <div>
              <p className="font-semibold text-sm">Analysis Error</p>
              <p className="text-sm opacity-80 mt-0.5">{error}</p>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}

export default ImageUploader
