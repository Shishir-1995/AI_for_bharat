import { useNavigate } from 'react-router-dom'
import { FileText, Search, BookOpen, ArrowRight, CheckCircle } from 'lucide-react'

export default function Dashboard() {
  const navigate = useNavigate()

  const features = [
    {
      icon: FileText,
      title: 'Summarize Clinical Notes',
      description: 'Generate concise summaries while preserving critical medical information',
      action: () => navigate('/process'),
      color: 'bg-blue-50 text-blue-600',
    },
    {
      icon: Search,
      title: 'Extract Terminology',
      description: 'Map medical terms to ICD-10 and SNOMED CT coding systems',
      action: () => navigate('/process'),
      color: 'bg-green-50 text-green-600',
    },
    {
      icon: BookOpen,
      title: 'Patient Education',
      description: 'Create patient-friendly education materials in simple language',
      action: () => navigate('/education'),
      color: 'bg-purple-50 text-purple-600',
    },
  ]

  return (
    <div className="space-y-8">
      {/* Feature Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {features.map((feature) => {
          const Icon = feature.icon
          return (
            <div
              key={feature.title}
              className="card hover:shadow-md transition-shadow cursor-pointer"
              onClick={feature.action}
            >
              <div className={`w-16 h-16 rounded-lg ${feature.color} flex items-center justify-center mb-4`}>
                <Icon className="w-8 h-8" />
              </div>
              <h3 className="text-lg font-semibold mb-2">{feature.title}</h3>
              <p className="text-gray-600 mb-4">{feature.description}</p>
              <button className="btn btn-primary">
                Start <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          )
        })}
      </div>

      {/* Recent Activity */}
      <div className="card">
        <h2 className="text-xl font-semibold mb-4">Recent Activity</h2>
        <div className="space-y-3">
          <div className="flex items-center gap-3 text-sm">
            <CheckCircle className="w-5 h-5 text-success" />
            <span>Summary generated - 2 minutes ago</span>
          </div>
          <div className="flex items-center gap-3 text-sm">
            <CheckCircle className="w-5 h-5 text-success" />
            <span>Terminology extracted - 15 minutes ago</span>
          </div>
          <div className="flex items-center gap-3 text-sm">
            <CheckCircle className="w-5 h-5 text-success" />
            <span>Patient education created - 1 hour ago</span>
          </div>
        </div>
      </div>

      {/* System Status */}
      <div className="text-center">
        <span className="badge badge-success">
          ✅ All systems operational
        </span>
      </div>
    </div>
  )
}
