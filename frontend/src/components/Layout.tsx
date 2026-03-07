import { ReactNode } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { Activity, LogOut, FileText, Search, BookOpen, History } from 'lucide-react'

interface LayoutProps {
  children: ReactNode
  user: any
  signOut?: () => void
}

export default function Layout({ children, user, signOut }: LayoutProps) {
  const location = useLocation()
  
  const navigation = [
    { name: 'Dashboard', href: '/', icon: Activity },
    { name: 'Process Note', href: '/process', icon: FileText },
    { name: 'Patient Education', href: '/education', icon: BookOpen },
    { name: 'Audit Log', href: '/audit', icon: History },
  ]
  
  const isActive = (path: string) => location.pathname === path
  
  return (
    <div className="min-h-screen bg-gray-100">
      {/* Header */}
      <header className="bg-primary text-white shadow-md">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center gap-3">
              <Activity className="w-8 h-8" />
              <h1 className="text-xl font-semibold">Clinical Documentation Assistant</h1>
            </div>
            <div className="flex items-center gap-4">
              <span className="text-sm">
                {user?.signInDetails?.loginId || user?.username || 'User'}
              </span>
              {signOut && (
                <button
                  onClick={signOut}
                  className="flex items-center gap-2 px-3 py-2 rounded-md hover:bg-primary-hover transition-colors"
                >
                  <LogOut className="w-4 h-4" />
                  <span className="text-sm">Sign Out</span>
                </button>
              )}
            </div>
          </div>
        </div>
      </header>

      {/* Warning Banner */}
      <div className="bg-warning-light border-b-2 border-warning">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-3">
          <div className="flex items-center gap-3">
            <span className="text-2xl">⚠️</span>
            <div>
              <strong className="text-yellow-900">IMPORTANT NOTICE:</strong>
              <span className="text-yellow-800 ml-2">
                This system is designed ONLY for synthetic or de-identified clinical data. 
                Do NOT use with real patient information.
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex space-x-8">
            {navigation.map((item) => {
              const Icon = item.icon
              return (
                <Link
                  key={item.name}
                  to={item.href}
                  className={`
                    flex items-center gap-2 px-3 py-4 text-sm font-medium border-b-2 transition-colors
                    ${isActive(item.href)
                      ? 'border-primary text-primary'
                      : 'border-transparent text-gray-600 hover:text-gray-900 hover:border-gray-300'
                    }
                  `}
                >
                  <Icon className="w-4 h-4" />
                  {item.name}
                </Link>
              )
            })}
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {children}
      </main>

      {/* Footer */}
      <footer className="bg-white border-t mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="text-center text-sm text-gray-600">
            <p>
              ⚠️ This tool is an assistive system and is not a substitute for professional medical judgment.
            </p>
            <p className="mt-2">
              Powered by AWS Bedrock AI | Version 1.0.0
            </p>
          </div>
        </div>
      </footer>
    </div>
  )
}
