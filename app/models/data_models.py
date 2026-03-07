"""Core data models for Clinical Documentation Assistant."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Dict, Any, Optional


class TermCategory(Enum):
    """Categories of medical terms."""
    DIAGNOSIS = "diagnosis"
    PROCEDURE = "procedure"
    MEDICATION = "medication"
    ANATOMY = "anatomy"
    VITAL_SIGN = "vital_sign"
    ALLERGY = "allergy"


class CodingSystem(Enum):
    """Medical coding systems."""
    ICD10 = "ICD-10"
    SNOMED_CT = "SNOMED CT"
    LOINC = "LOINC"


class RiskLevel(Enum):
    """Privacy risk levels."""
    NONE = "none"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class TaskType(Enum):
    """Types of processing tasks."""
    SUMMARIZATION = "summarization"
    TERMINOLOGY = "terminology"
    EDUCATION = "education"
    WORKFLOW = "workflow"


@dataclass
class FlaggedItem:
    """Item flagged for review."""
    section: str
    reason: str
    severity: str  # "low", "medium", "high"
    position: Optional[int] = None


@dataclass
class SummaryResult:
    """Result of clinical note summarization."""
    summary_text: str
    confidence_score: float  # 0.0 to 1.0
    flagged_items: List[FlaggedItem]
    critical_info_preserved: bool
    processing_time_seconds: float
    temporal_sequence_maintained: bool
    disclaimer: str = "This output requires professional review and validation. Not a substitute for professional medical judgment."


@dataclass
class MedicalTerm:
    """Extracted medical term."""
    text: str
    category: TermCategory
    start_position: int
    end_position: int
    context: str


@dataclass
class AlternativeCode:
    """Alternative coding option."""
    code: str
    description: str
    confidence: float


@dataclass
class StandardizedCode:
    """Standardized medical code."""
    code: str
    description: str
    coding_system: CodingSystem
    confidence: float  # 0.0 to 1.0
    alternatives: List[AlternativeCode] = field(default_factory=list)


@dataclass
class DetectedIdentifier:
    """Detected patient identifier."""
    identifier_type: str  # "name", "mrn", "ssn", "dob", "phone", "address"
    value: str
    position: int
    confidence: float


@dataclass
class PrivacyValidationResult:
    """Result of privacy validation."""
    is_valid: bool
    detected_identifiers: List[DetectedIdentifier]
    risk_level: RiskLevel
    rejection_reason: Optional[str] = None


@dataclass
class HallucinationFlag:
    """Flagged potential hallucination."""
    content: str
    reason: str
    confidence: float
    position: Optional[int] = None


@dataclass
class ConfidenceScore:
    """Confidence scoring result."""
    overall_score: float  # 0.0 to 1.0
    component_scores: Dict[str, float]
    requires_review: bool
    low_confidence_sections: List[str]
    hallucination_flags: List[HallucinationFlag]


@dataclass
class TemplateField:
    """Field in a documentation template."""
    name: str
    field_type: str
    required: bool
    default_value: Optional[Any] = None
    validation_rule: Optional[str] = None


@dataclass
class ValidationRule:
    """Validation rule for template field."""
    rule_type: str
    parameters: Dict[str, Any]


@dataclass
class DocumentTemplate:
    """Clinical documentation template."""
    template_id: str
    specialty: str
    fields: List[TemplateField]
    required_fields: List[str]
    validation_rules: Dict[str, ValidationRule]
    workflow_pattern: str


@dataclass
class PopulatedTemplate:
    """Template with populated fields."""
    template: DocumentTemplate
    filled_fields: Dict[str, Any]
    confidence_scores: Dict[str, float]
    missing_fields: List[str]


@dataclass
class WorkflowSuggestion:
    """Suggested workflow action."""
    action: str
    description: str
    required_fields: List[str]
    priority: str  # "low", "medium", "high"


@dataclass
class ContentStructure:
    """Structure of patient education content."""
    headings: List[str]
    bullet_points: List[str]
    next_steps: List[str]


@dataclass
class ReadabilityScore:
    """Readability assessment."""
    grade_level: float
    flesch_reading_ease: float
    flesch_kincaid_grade: float
    smog_index: float


@dataclass
class PlainLanguageTranslation:
    """Plain language translation of medical term."""
    original_term: str
    plain_language: str
    analogy: Optional[str] = None
    explanation: Optional[str] = None


@dataclass
class EducationMaterial:
    """Patient education material."""
    content: str
    reading_level: float
    structure: ContentStructure
    disclaimers: List[str]
    source_clinical_info: str
    generation_timestamp: datetime


@dataclass
class ScopeAssessment:
    """Assessment of scenario scope."""
    in_scope: bool
    confidence: float
    reason: str
    recommendation: str


@dataclass
class ValidationResult:
    """Validation result."""
    is_valid: bool
    missing_items: List[str]
    completeness_score: float
    issues: List[str] = field(default_factory=list)
