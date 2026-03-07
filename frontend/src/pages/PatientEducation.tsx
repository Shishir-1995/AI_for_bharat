import { useState } from 'react'
import { BookOpen, Download, Mail, Printer } from 'lucide-react'

export default function PatientEducation() {
  const [clinicalInfo, setClinicalInfo] = useState('')
  const [topic, setTopic] = useState('')
  const [generatedMaterial, setGeneratedMaterial] = useState<any>(null)

  const handleGenerate = () => {
    // Simulate generation
    setGeneratedMaterial({
      content: `Understanding ${topic || 'Your Condition'}

What is ${topic || 'this condition'}?
This is a health condition that affects your body. Think of it like a car that needs regular maintenance - your body needs care and attention to work properly.

Key Points:
• Your condition can be managed with proper care
• Taking your medicine as prescribed is important
• Healthy eating and exercise help
• Regular check-ups with your doctor are necessary

What to do:
• Take your medications every day
• Eat healthy foods like fruits and vegetables
• Exercise for 30 minutes most days
• Keep track of how you feel

When to call your doctor:
• If you feel worse or have new symptoms
• If your medicine causes problems
• If you have questions about your care

Important: This information is for educational purposes only. Always consult your healthcare provider for medical advice.`,
      reading_level: 7.2,
      disclaimers: [
        'This information is for educational purposes only.',
        'Always consult your healthcare provider for medical advice.'
      ]
    })
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div className="card">
        <h2 className="text-2xl font-semibold mb-6 flex items-center gap-2">
          <BookOpen className="w-6 h-6" />
          Patient Education Material Generator
        </h2>

        {/* Input Section */}
        <div className="space-y-4 mb-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Clinical Information
            </label>
            <textarea
              value={clinicalInfo}
              onChange={(e) => setClinicalInfo(e.target.value)}
              rows={5}
              className="w-full px-4 py-3 border border-gray-300 rounded-md focus:ring-2 focus:ring-primary focus:border-transparent"
              placeholder="Enter clinical information..."
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Topic
            </label>
            <input
              type="text"
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              className="w-full px-4 py-3 border border-gray-300 rounded-md focus:ring-2 focus:ring-primary focus:border-transparent"
              placeholder="e.g., Type 2 Diabetes Management"
            />
          </div>

          <button
            onClick={handleGenerate}
            disabled={!clinicalInfo.trim() || !topic.trim()}
            className="btn btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Generate Patient Material →
          </button>
        </div>

        {/* Generated Material */}
        {generatedMaterial && (
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-semibold">Generated Material</h3>
              <span className="badge badge-success">
                Reading Level: {generatedMaterial.reading_level}
              </span>
            </div>

            <div className="bg-gray-50 border border-gray-200 rounded-lg p-6">
              <div className="prose prose-sm max-w-none">
                {generatedMaterial.content.split('\n\n').map((paragraph: string, idx: number) => (
                  <p key={idx} className="mb-4 whitespace-pre-wrap">{paragraph}</p>
                ))}
              </div>
            </div>

            <div className="bg-warning-light border border-warning rounded-lg p-4">
              <p className="text-sm text-yellow-900">
                <strong>⚠️ Important:</strong> {generatedMaterial.disclaimers[0]}
              </p>
            </div>

            <div className="flex gap-3">
              <button 
                onClick={() => window.print()}
                className="btn btn-primary"
              >
                <Printer className="w-4 h-4" />
                Print
              </button>
              <button 
                onClick={() => {
                  const blob = new Blob([generatedMaterial.content], { type: 'text/plain' })
                  const url = URL.createObjectURL(blob)
                  const a = document.createElement('a')
                  a.href = url
                  a.download = `patient-education-${topic.replace(/\s+/g, '-').toLowerCase()}.txt`
                  document.body.appendChild(a)
                  a.click()
                  document.body.removeChild(a)
                  URL.revokeObjectURL(url)
                }}
                className="btn btn-primary"
              >
                <Download className="w-4 h-4" />
                Download
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
