"""API request and response schemas."""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class ValidateRequest(BaseModel):
    """Request to validate input for privacy."""
    clinical_text: str = Field(..., description="Clinical text to validate")
    user_id: str = Field(..., description="User ID for audit logging")


class ValidateResponse(BaseModel):
    """Response from privacy validation."""
    is_valid: bool
    risk_level: str
    rejection_reason: Optional[str] = None
    detected_identifiers_count: int


class ProcessRequest(BaseModel):
    """Request to process clinical note."""
    clinical_note: str = Field(..., description="Clinical note to process")
    user_id: str = Field(..., description="User ID for audit logging")
    include_summary: bool = Field(default=True, description="Generate summary")
    include_terminology: bool = Field(default=True, description="Extract terminology")
    include_education: bool = Field(default=False, description="Generate patient education")
    education_topic: Optional[str] = Field(default=None, description="Topic for education material")


class FlaggedItemResponse(BaseModel):
    """Flagged item in output."""
    section: str
    reason: str
    severity: str


class SummaryResponse(BaseModel):
    """Summary result."""
    summary_text: str
    confidence_score: float
    flagged_items: List[FlaggedItemResponse]
    critical_info_preserved: bool
    processing_time_seconds: float
    disclaimer: str


class MedicalTermResponse(BaseModel):
    """Extracted medical term."""
    text: str
    category: str
    context: str


class StandardizedCodeResponse(BaseModel):
    """Standardized medical code."""
    code: str
    description: str
    coding_system: str
    confidence: float


class TerminologyResponse(BaseModel):
    """Terminology extraction result."""
    terms: List[MedicalTermResponse]
    icd10_codes: List[StandardizedCodeResponse]
    snomed_codes: List[StandardizedCodeResponse]


class EducationMaterialResponse(BaseModel):
    """Patient education material."""
    content: str
    reading_level: float
    disclaimers: List[str]


class ProcessResponse(BaseModel):
    """Response from processing request."""
    request_id: str
    summary: Optional[SummaryResponse] = None
    terminology: Optional[TerminologyResponse] = None
    patient_education: Optional[EducationMaterialResponse] = None
    confidence_score: float
    high_review_flags: List[str]
    requires_approval: bool
    disclaimer: str = "This tool is an assistive system and is not a substitute for professional medical judgment."


class ApproveRequest(BaseModel):
    """Request to approve reviewed output."""
    request_id: str = Field(..., description="Request ID to approve")
    user_id: str = Field(..., description="User ID approving the output")
    approved: bool = Field(..., description="Whether output is approved")
    modifications: Optional[str] = Field(default=None, description="Any modifications made")


class ApproveResponse(BaseModel):
    """Response from approval request."""
    request_id: str
    approved: bool
    timestamp: datetime


class AuditLogResponse(BaseModel):
    """Audit log entry."""
    timestamp: str
    user_id: str
    action: str
    data_hash: str
    data_length: int


class HealthCheckResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    timestamp: datetime
