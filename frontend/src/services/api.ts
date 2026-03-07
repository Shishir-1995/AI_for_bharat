import axios from 'axios'
import { fetchAuthSession } from 'aws-amplify/auth'

const API_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

// Create axios instance
const api = axios.create({
  baseURL: API_URL,
  timeout: 120000, // 120 seconds for AI processing
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add auth token to requests
api.interceptors.request.use(async (config) => {
  try {
    const session = await fetchAuthSession()
    const token = session.tokens?.idToken?.toString()
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
  } catch (error) {
    console.error('Error getting auth token:', error)
  }
  return config
})

// API Types
export interface ValidateRequest {
  clinical_text: string
  user_id: string
}

export interface ValidateResponse {
  is_valid: boolean
  risk_level: string
  rejection_reason?: string
  detected_identifiers_count: number
}

export interface ProcessRequest {
  clinical_note: string
  user_id: string
  include_summary: boolean
  include_terminology: boolean
  include_education: boolean
  education_topic?: string
}

export interface ProcessResponse {
  request_id: string
  summary?: {
    summary_text: string
    confidence_score: number
    flagged_items: Array<{
      section: string
      reason: string
      severity: string
    }>
    critical_info_preserved: boolean
    processing_time_seconds: number
    disclaimer: string
  }
  terminology?: {
    terms: Array<{
      text: string
      category: string
      context: string
    }>
    icd10_codes: Array<{
      code: string
      description: string
      coding_system: string
      confidence: number
    }>
    snomed_codes: Array<{
      code: string
      description: string
      coding_system: string
      confidence: number
    }>
  }
  patient_education?: {
    content: string
    reading_level: number
    disclaimers: string[]
  }
  confidence_score: number
  high_review_flags: string[]
  requires_approval: boolean
  disclaimer: string
}

export interface ApproveRequest {
  request_id: string
  user_id: string
  approved: boolean
  modifications?: string
}

export interface AuditLogEntry {
  timestamp: string
  user_id: string
  action: string
  data_hash: string
  data_length: number
}

// API Functions
export const validateInput = async (data: ValidateRequest): Promise<ValidateResponse> => {
  const response = await api.post('/validate', data)
  return response.data
}

export const processNote = async (data: ProcessRequest): Promise<ProcessResponse> => {
  const response = await api.post('/process', data)
  return response.data
}

export const approveOutput = async (data: ApproveRequest) => {
  const response = await api.post('/review/approve', data)
  return response.data
}

export const getAuditLog = async (requestId?: string): Promise<AuditLogEntry[]> => {
  const url = requestId ? `/audit/${requestId}` : '/audit'
  const response = await api.get(url)
  return response.data
}

export const healthCheck = async () => {
  const response = await api.get('/health')
  return response.data
}

export default api
