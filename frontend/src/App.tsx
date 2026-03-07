import { Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import ProcessNote from './pages/ProcessNote'
import Results from './pages/Results'
import PatientEducation from './pages/PatientEducation'
import AuditLog from './pages/AuditLog'

function App() {
  // Mock user for demo purposes - no authentication required
  const mockUser = {
    username: 'demo_physician',
    signInDetails: {
      loginId: 'demo@healthified.ai'
    }
  }

  return (
    <Layout user={mockUser} signOut={undefined}>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/process" element={<ProcessNote />} />
        <Route path="/results/:requestId" element={<Results />} />
        <Route path="/education" element={<PatientEducation />} />
        <Route path="/audit" element={<AuditLog />} />
      </Routes>
    </Layout>
  )
}

export default App
