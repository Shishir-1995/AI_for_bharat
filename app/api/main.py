"""FastAPI application for Clinical Documentation Assistant."""

import uuid
from datetime import datetime
from typing import List
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from config.settings import settings
from config.logging_config import logger
from app.api.schemas import (
    ValidateRequest,
    ValidateResponse,
    ProcessRequest,
    ProcessResponse,
    ApproveRequest,
    ApproveResponse,
    AuditLogResponse,
    HealthCheckResponse,
    SummaryResponse,
    TerminologyResponse,
    EducationMaterialResponse,
    FlaggedItemResponse,
    MedicalTermResponse,
    StandardizedCodeResponse
)
from app.core.privacy_guardian import DataPrivacyGuardian
from app.core.summarizer import ClinicalNoteSummarizer
from app.core.terminology_mapper import MedicalTerminologyProcessor
from app.core.education_generator import PatientEducationGenerator
from app.core.confidence_scoring import ConfidenceScoringModule
from app.models.data_models import CodingSystem, TaskType


# Initialize FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-powered clinical documentation assistant for synthetic data"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
privacy_guardian = DataPrivacyGuardian()
summarizer = ClinicalNoteSummarizer()
terminology_processor = MedicalTerminologyProcessor()
education_generator = PatientEducationGenerator()
confidence_scorer = ConfidenceScoringModule()

# In-memory storage for processed requests (in production, use database)
processed_requests = {}


@app.get("/", response_model=HealthCheckResponse)
async def root():
    """Root endpoint - health check."""
    return HealthCheckResponse(
        status="healthy",
        version=settings.app_version,
        timestamp=datetime.utcnow()
    )


@app.post("/validate", response_model=ValidateResponse)
async def validate_input(request: ValidateRequest):
    """
    Validate input for privacy compliance.
    
    This endpoint checks if the input contains real patient identifiers
    and rejects processing if detected.
    """
    logger.info(f"Validation request from user: {request.user_id}")
    
    try:
        # Validate input
        result = privacy_guardian.validate_input(request.clinical_text)
        
        # Log access
        privacy_guardian.log_access(
            user_id=request.user_id,
            action="validate",
            data_summary=f"Text length: {len(request.clinical_text)}"
        )
        
        return ValidateResponse(
            is_valid=result.is_valid,
            risk_level=result.risk_level.value,
            rejection_reason=result.rejection_reason,
            detected_identifiers_count=len(result.detected_identifiers)
        )
    
    except Exception as e:
        logger.error(f"Validation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Validation failed: {str(e)}"
        )


@app.post("/process", response_model=ProcessResponse)
async def process_clinical_note(request: ProcessRequest):
    """
    Process clinical note with summarization, terminology extraction,
    and optional patient education generation.
    
    This endpoint performs privacy validation first, then processes
    the note according to the requested operations.
    """
    logger.info(f"Process request from user: {request.user_id}")
    
    # Generate request ID
    request_id = str(uuid.uuid4())
    
    try:
        # Step 1: Privacy validation
        if settings.enable_privacy_validation:
            validation_result = privacy_guardian.validate_input(request.clinical_note)
            
            if not validation_result.is_valid:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=validation_result.rejection_reason
                )
        
        # Log access
        privacy_guardian.log_access(
            user_id=request.user_id,
            action="process",
            data_summary=f"Request ID: {request_id}, Length: {len(request.clinical_note)}"
        )
        
        # Initialize response components
        summary_response = None
        terminology_response = None
        education_response = None
        high_review_flags = []
        
        # Step 2: Summarization
        if request.include_summary:
            logger.info("Generating summary")
            summary_result = summarizer.summarize(request.clinical_note)
            
            # Convert to response model
            summary_response = SummaryResponse(
                summary_text=summary_result.summary_text,
                confidence_score=summary_result.confidence_score,
                flagged_items=[
                    FlaggedItemResponse(
                        section=item.section,
                        reason=item.reason,
                        severity=item.severity
                    )
                    for item in summary_result.flagged_items
                ],
                critical_info_preserved=summary_result.critical_info_preserved,
                processing_time_seconds=summary_result.processing_time_seconds,
                disclaimer=summary_result.disclaimer
            )
            
            # Check confidence
            if summary_result.confidence_score < 0.7:
                high_review_flags.append("Summary has low confidence score")
            
            if summary_result.flagged_items:
                high_review_flags.append(f"{len(summary_result.flagged_items)} items flagged in summary")
        
        # Step 3: Terminology extraction
        if request.include_terminology:
            logger.info("Extracting terminology")
            terms = terminology_processor.extract_terms(request.clinical_note)
            
            # Map to ICD-10 and SNOMED CT
            icd10_codes = []
            snomed_codes = []
            
            for term in terms[:10]:  # Limit to first 10 terms
                # Map to ICD-10
                icd10_mappings = terminology_processor.standardize_term(
                    term.text,
                    CodingSystem.ICD10
                )
                icd10_codes.extend(icd10_mappings)
                
                # Map to SNOMED CT
                snomed_mappings = terminology_processor.standardize_term(
                    term.text,
                    CodingSystem.SNOMED_CT
                )
                snomed_codes.extend(snomed_mappings)
            
            terminology_response = TerminologyResponse(
                terms=[
                    MedicalTermResponse(
                        text=term.text,
                        category=term.category.value,
                        context=term.context[:100]
                    )
                    for term in terms[:20]  # Limit to 20 terms
                ],
                icd10_codes=[
                    StandardizedCodeResponse(
                        code=code.code,
                        description=code.description,
                        coding_system=code.coding_system.value,
                        confidence=code.confidence
                    )
                    for code in icd10_codes[:10]
                ],
                snomed_codes=[
                    StandardizedCodeResponse(
                        code=code.code,
                        description=code.description,
                        coding_system=code.coding_system.value,
                        confidence=code.confidence
                    )
                    for code in snomed_codes[:10]
                ]
            )
            
            # Check for low confidence mappings
            low_confidence_codes = [
                code for code in icd10_codes + snomed_codes
                if code.confidence < 0.7
            ]
            if low_confidence_codes:
                high_review_flags.append(f"{len(low_confidence_codes)} terminology mappings have low confidence")
        
        # Step 4: Patient education (optional)
        if request.include_education and request.education_topic:
            logger.info(f"Generating patient education for: {request.education_topic}")
            education_material = education_generator.generate_material(
                clinical_info=request.clinical_note,
                topic=request.education_topic
            )
            
            education_response = EducationMaterialResponse(
                content=education_material.content,
                reading_level=education_material.reading_level,
                disclaimers=education_material.disclaimers
            )
            
            # Check reading level
            if education_material.reading_level > 8.0:
                high_review_flags.append(f"Education material reading level ({education_material.reading_level:.1f}) exceeds target")
        
        # Step 5: Overall confidence scoring
        if summary_response:
            confidence_result = confidence_scorer.score_output(
                input_text=request.clinical_note,
                output_text=summary_response.summary_text,
                task_type=TaskType.SUMMARIZATION
            )
            
            overall_confidence = confidence_result.overall_score
            
            # Add hallucination flags
            if confidence_result.hallucination_flags:
                high_review_flags.append(f"{len(confidence_result.hallucination_flags)} potential hallucinations detected")
        else:
            overall_confidence = 0.8  # Default
        
        # Determine if approval required
        requires_approval = len(high_review_flags) > 0 or overall_confidence < 0.7
        
        # Build response
        response = ProcessResponse(
            request_id=request_id,
            summary=summary_response,
            terminology=terminology_response,
            patient_education=education_response,
            confidence_score=overall_confidence,
            high_review_flags=high_review_flags,
            requires_approval=requires_approval
        )
        
        # Store for approval workflow
        processed_requests[request_id] = {
            "response": response,
            "timestamp": datetime.utcnow(),
            "user_id": request.user_id,
            "approved": False
        }
        
        logger.info(f"Processing complete: request_id={request_id}, confidence={overall_confidence:.2f}")
        
        return response
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Processing error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Processing failed: {str(e)}"
        )


@app.post("/review/approve", response_model=ApproveResponse)
async def approve_output(request: ApproveRequest):
    """
    Approve or reject reviewed output.
    
    This endpoint allows users to approve outputs after review,
    implementing the human-in-the-loop workflow.
    """
    logger.info(f"Approval request for: {request.request_id}")
    
    # Check if request exists
    if request.request_id not in processed_requests:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Request ID {request.request_id} not found"
        )
    
    # Update approval status
    processed_requests[request.request_id]["approved"] = request.approved
    processed_requests[request.request_id]["approved_by"] = request.user_id
    processed_requests[request.request_id]["approved_at"] = datetime.utcnow()
    
    if request.modifications:
        processed_requests[request.request_id]["modifications"] = request.modifications
    
    # Log approval
    privacy_guardian.log_access(
        user_id=request.user_id,
        action="approve" if request.approved else "reject",
        data_summary=f"Request ID: {request.request_id}"
    )
    
    return ApproveResponse(
        request_id=request.request_id,
        approved=request.approved,
        timestamp=datetime.utcnow()
    )


@app.get("/audit/{request_id}", response_model=List[AuditLogResponse])
async def get_audit_log(request_id: str = None):
    """
    Retrieve audit log entries.
    
    Returns audit trail for compliance and tracking purposes.
    """
    logger.info(f"Audit log request for: {request_id if request_id else 'all'}")
    
    audit_logs = privacy_guardian.get_audit_log()
    
    # Filter by request_id if provided
    if request_id:
        audit_logs = [
            log for log in audit_logs
            if request_id in log.get("data_hash", "")
        ]
    
    return [
        AuditLogResponse(**log)
        for log in audit_logs
    ]


@app.get("/health", response_model=HealthCheckResponse)
async def health_check():
    """Health check endpoint."""
    return HealthCheckResponse(
        status="healthy",
        version=settings.app_version,
        timestamp=datetime.utcnow()
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload
    )
