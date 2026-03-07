import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useMutation } from 'react-query'
import { AlertCircle, CheckCircle, Loader, Upload } from 'lucide-react'
import { validateInput, processNote } from '../services/api'

export default function ProcessNote() {
  const navigate = useNavigate()
  const [clinicalNote, setClinicalNote] = useState('')
  const [includeSummary, setIncludeSummary] = useState(true)
  const [includeTerminology, setIncludeTerminology] = useState(true)
  const [includeEducation, setIncludeEducation] = useState(false)
  const [educationTopic, setEducationTopic] = useState('')
  const [validationResult, setValidationResult] = useState<any>(null)

  const validateMutation = useMutation(validateInput, {
    onSuccess: (data) => {
      setValidationResult(data)
      if (data.is_valid) {
        // Auto-proceed to processing after successful validation
        setTimeout(() => handleProcess(), 1500)
      }
    },
  })

  const processMutation = useMutation(processNote, {
    onSuccess: (data) => {
      navigate(`/results/${data.request_id}`, { state: { result: data } })
    },
  })

  const handleValidateAndProcess = () => {
    setValidationResult(null)
    validateMutation.mutate({
      clinical_text: clinicalNote,
      user_id: 'demo_physician',
    })
  }

  const handleProcess = () => {
    processMutation.mutate({
      clinical_note: clinicalNote,
      user_id: 'demo_physician',
      include_summary: includeSummary,
      include_terminology: includeTerminology,
      include_education: includeEducation,
      education_topic: educationTopic || undefined,
    })
  }

  const wordCount = clinicalNote.trim().split(/\s+/).filter(Boolean).length

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div className="card">
        <h2 className="text-2xl font-semibold mb-6">Process Clinical Note</h2>

        {/* Clinical Note Input */}
        <div className="mb-6">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Clinical Note Input
          </label>
          <textarea
            value={clinicalNote}
            onChange={(e) => setClinicalNote(e.target.value)}
            rows={12}
            className="w-full px-4 py-3 border border-gray-300 rounded-md focus:ring-2 focus:ring-primary focus:border-transparent"
            placeholder="Enter synthetic clinical note here..."
          />
          <div className="mt-2 text-sm text-gray-500">
            {wordCount} / 5000 words
          </div>
        </div>

        {/* Processing Options */}
        <div className="mb-6">
          <label className="block text-sm font-medium text-gray-700 mb-3">
            Processing Options
          </label>
          <div className="space-y-3">
            <label className="flex items-center gap-2">
              <input
                type="checkbox"
                checked={includeSummary}
                onChange={(e) => setIncludeSummary(e.target.checked)}
                className="w-4 h-4 text-primary rounded focus:ring-primary"
              />
              <span className="text-sm">Generate Summary</span>
            </label>
            <label className="flex items-center gap-2">
              <input
                type="checkbox"
                checked={includeTerminology}
                onChange={(e) => setIncludeTerminology(e.target.checked)}
                className="w-4 h-4 text-primary rounded focus:ring-primary"
              />
              <span className="text-sm">Extract Medical Terminology</span>
            </label>
            <label className="flex items-center gap-2">
              <input
                type="checkbox"
                checked={includeEducation}
                onChange={(e) => setIncludeEducation(e.target.checked)}
                className="w-4 h-4 text-primary rounded focus:ring-primary"
              />
              <span className="text-sm">Generate Patient Education Material</span>
            </label>
            {includeEducation && (
              <div className="ml-6">
                <input
                  type="text"
                  value={educationTopic}
                  onChange={(e) => setEducationTopic(e.target.value)}
                  placeholder="Topic (e.g., Hypertension Management)"
                  className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm"
                />
              </div>
            )}
          </div>
        </div>

        {/* Validation Result */}
        {validationResult && (
          <div className={`mb-6 p-4 rounded-lg ${
            validationResult.is_valid 
              ? 'bg-success-light border-2 border-success' 
              : 'bg-danger-light border-2 border-danger'
          }`}>
            <div className="flex items-center gap-3 mb-2">
              {validationResult.is_valid ? (
                <CheckCircle className="w-6 h-6 text-success" />
              ) : (
                <AlertCircle className="w-6 h-6 text-danger" />
              )}
              <h3 className="font-semibold">
                {validationResult.is_valid ? 'Validation Passed' : 'Validation Failed'}
              </h3>
            </div>
            <div className="text-sm space-y-1">
              <p><strong>Risk Level:</strong> {validationResult.risk_level}</p>
              <p><strong>Identifiers Detected:</strong> {validationResult.detected_identifiers_count}</p>
              {validationResult.rejection_reason && (
                <p className="mt-2 text-red-800">
                  <strong>⛔ {validationResult.rejection_reason}</strong>
                </p>
              )}
              {validationResult.is_valid && (
                <p className="mt-2 text-green-800">
                  ✓ No real patient identifiers found. Safe to process.
                </p>
              )}
            </div>
          </div>
        )}

        {/* Action Buttons */}
        <div className="flex gap-3">
          <button
            onClick={handleValidateAndProcess}
            disabled={!clinicalNote.trim() || validateMutation.isLoading || processMutation.isLoading}
            className="btn btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {validateMutation.isLoading || processMutation.isLoading ? (
              <>
                <Loader className="w-4 h-4 animate-spin" />
                {validateMutation.isLoading ? 'Validating...' : 'Processing...'}
              </>
            ) : (
              <>
                <Upload className="w-4 h-4" />
                Validate & Process
              </>
            )}
          </button>
        </div>

        {/* Error Display */}
        {(validateMutation.isError || processMutation.isError) && (
          <div className="mt-4 p-4 bg-danger-light border border-danger rounded-lg">
            <p className="text-sm text-red-800">
              <strong>Error:</strong> {
                (validateMutation.error as any)?.message || 
                (processMutation.error as any)?.message || 
                'An error occurred'
              }
            </p>
          </div>
        )}
      </div>
    </div>
  )
}
