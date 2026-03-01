import { Routes, Route } from 'react-router-dom'
import { Authenticator } from '@aws-amplify/ui-react'
import '@aws-amplify/ui-react/styles.css'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import ProcessNote from './pages/ProcessNote'
import Results from './pages/Results'
import PatientEducation from './pages/PatientEducation'
import AuditLog from './pages/AuditLog'

function App() {
  return (
    <Authenticator>
      {({ signOut, user }) => (
        <Layout user={user} signOut={signOut}>
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/process" element={<ProcessNote />} />
            <Route path="/results/:requestId" element={<Results />} />
            <Route path="/education" element={<PatientEducation />} />
            <Route path="/audit" element={<AuditLog />} />
          </Routes>
        </Layout>
      )}
    </Authenticator>
  )
}

export default App
