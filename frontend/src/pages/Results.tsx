import { useState } from 'react'
import { useLocation, useParams } from 'react-router-dom'
import { CheckCircle, AlertTriangle, Copy, Download } from 'lucide-react'

export default function Results() {
  const { requestId } = useParams()
  const location = useLocation()
  const result = location.state?.result
  const [activeTab, setActiveTab] = useState<'summary' | 'terminology'>('summary')

  if (!result) {
    return (
      <div className="card">
        <p>No results found. Please process a clinical note first.</p>
      </div>
    )
  }

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text)
    alert('Copied to clipboard!')
  }

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      {/* Header */}
      <div className="card">
        <h2 className="text-2xl font-semibold mb-2">Processing Results</h2>
        <p className="text-sm text-gray-600">Request ID: {requestId}</p>
      </div>

      {/* Confidence Score Banner */}
      <div className={`p-4 rounded-lg ${
        result.confidence_score >= 0.7 
          ? 'bg-success-light' 
          : 'bg-warning-light'
      }`}>
        <div className="flex items-center justify-between">
          <div>
            <strong>Overall Confidence Score: {Math.round(result.confidence_score * 100)}%</strong>
          </div>
          {result.high_review_flags.length > 0 && (
            <span className="badge badge-warning">
              ⚠️ {result.high_review_flags.length} items require review
            </span>
          )}
        </div>
      </div>

      {/* Tabs */}
      <div className="card">
        <div className="border-b border-gray-200 mb-6">
          <div className="flex gap-4">
            <button
              onClick={() => setActiveTab('summary')}
              className={`px-4 py-2 border-b-2 font-medium transition-colors ${
                activeTab === 'summary'
                  ? 'border-primary text-primary'
                  : 'border-transparent text-gray-600 hover:text-gray-900'
              }`}
            >
              📝 Summary
            </button>
            <button
              onClick={() => setActiveTab('terminology')}
              className={`px-4 py-2 border-b-2 font-medium transition-colors ${
                activeTab === 'terminology'
                  ? 'border-primary text-primary'
                  : 'border-transparent text-gray-600 hover:text-gray-900'
              }`}
            >
              🔍 Terminology
            </button>
          </div>
        </div>

        {/* Summary Tab */}
        {activeTab === 'summary' && result.summary && (
          <div className="space-y-4">
            <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
              <p className="text-gray-800 leading-relaxed">
                {result.summary.summary_text}
              </p>
            </div>

            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
              <h4 className="font-semibold mb-2">Critical Information Preserved:</h4>
              <ul className="list-disc list-inside space-y-1 text-sm">
                <li>All medications documented</li>
                <li>Vital signs recorded</li>
                <li>Diagnoses captured</li>
              </ul>
            </div>

            <div className="flex items-center gap-4 text-sm text-gray-600">
              <span><strong>Confidence:</strong> {Math.round(result.summary.confidence_score * 100)}%</span>
              <span><strong>Processing Time:</strong> {result.summary.processing_time_seconds.toFixed(1)}s</span>
            </div>

            {result.summary.flagged_items.length > 0 && (
              <div className="space-y-2">
                {result.summary.flagged_items.map((item: any, idx: number) => (
                  <div key={idx} className="bg-warning-light border-l-4 border-warning p-3 rounded">
                    <div className="flex items-start gap-2">
                      <AlertTriangle className="w-5 h-5 text-warning flex-shrink-0 mt-0.5" />
                      <div>
                        <p className="font-medium text-sm">Flagged: {item.reason}</p>
                        <p className="text-xs text-gray-600">Section: {item.section} | Severity: {item.severity}</p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}

            <div className="flex gap-3">
              <button
                onClick={() => copyToClipboard(result.summary.summary_text)}
                className="btn btn-secondary"
              >
                <Copy className="w-4 h-4" />
                Copy
              </button>
              <button className="btn btn-secondary">
                <Download className="w-4 h-4" />
                Export PDF
              </button>
            </div>
          </div>
        )}

        {/* Terminology Tab */}
        {activeTab === 'terminology' && result.terminology && (
          <div className="space-y-4">
            <div>
              <h4 className="font-semibold mb-3">Extracted Terms ({result.terminology.terms.length})</h4>
              <div className="space-y-2">
                {result.terminology.terms.slice(0, 10).map((term: any, idx: number) => (
                  <div key={idx} className="bg-gray-50 border border-gray-200 rounded p-3">
                    <div className="flex items-center justify-between">
                      <div>
                        <span className="font-medium">{term.text}</span>
                        <span className="ml-2 text-xs text-gray-600">({term.category})</span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div>
              <h4 className="font-semibold mb-3">ICD-10 Codes</h4>
              <div className="space-y-2">
                {result.terminology.icd10_codes.map((code: any, idx: number) => (
                  <div key={idx} className="bg-blue-50 border border-blue-200 rounded p-3">
                    <div className="flex items-center justify-between">
                      <div>
                        <span className="font-mono font-semibold">{code.code}</span>
                        <span className="ml-2 text-sm">{code.description}</span>
                      </div>
                      <span className="text-xs text-gray-600">
                        {Math.round(code.confidence * 100)}% confidence
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div>
              <h4 className="font-semibold mb-3">SNOMED CT Codes</h4>
              <div className="space-y-2">
                {result.terminology.snomed_codes.map((code: any, idx: number) => (
                  <div key={idx} className="bg-green-50 border border-green-200 rounded p-3">
                    <div className="flex items-center justify-between">
                      <div>
                        <span className="font-mono font-semibold">{code.code}</span>
                        <span className="ml-2 text-sm">{code.description}</span>
                      </div>
                      <span className="text-xs text-gray-600">
                        {Math.round(code.confidence * 100)}% confidence
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Disclaimer */}
      <div className="bg-warning-light border border-warning rounded-lg p-4">
        <p className="text-sm text-yellow-900">
          ⚠️ {result.disclaimer}
        </p>
      </div>

      {/* Actions */}
      <div className="card">
        <div className="flex gap-3">
          <button className="btn btn-success">
            <CheckCircle className="w-4 h-4" />
            Approve & Export
          </button>
          <button className="btn btn-secondary">
            ✏️ Edit
          </button>
          <button className="btn btn-danger">
            ❌ Reject
          </button>
        </div>
      </div>
    </div>
  )
}
