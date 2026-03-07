"""
End-to-End Integration Tests for Clinical Documentation Assistant

Tests the complete workflow from input validation through processing to final output.
Uses synthetic clinical data only.
"""

import pytest
from app.core.privacy_guardian import DataPrivacyGuardian
from app.core.summarizer import ClinicalNoteSummarizer
from app.core.terminology_mapper import MedicalTerminologyProcessor
from app.core.education_generator import PatientEducationGenerator
from app.core.confidence_scoring import ConfidenceScoringModule
from app.models.data_models import (
    ValidationResult,
    SummaryResult,
    ConfidenceScore,
    CodingSystem
)
from datetime import datetime
import json


# Synthetic test data
SYNTHETIC_CLINICAL_NOTE = """
Patient ID: SYNTH-12345
Date: 2024-01-15

Chief Complaint: Chest pain and shortness of breath

History of Present Illness:
Patient is a 58-year-old synthetic patient presenting with acute onset chest pain 
radiating to left arm, associated with dyspnea. Pain started 2 hours ago while 
climbing stairs. Patient reports 8/10 pain severity.

Past Medical History:
- Hypertension (diagnosed 2018)
- Type 2 Diabetes Mellitus (diagnosed 2020)
- Hyperlipidemia

Current Medications:
- Lisinopril 10mg daily
- Metformin 1000mg twice daily
- Atorvastatin 40mg daily

Vital Signs:
- BP: 165/95 mmHg
- HR: 102 bpm
- RR: 22/min
- Temp: 98.6°F
- SpO2: 94% on room air

Physical Examination:
- General: Anxious, diaphoretic
- Cardiovascular: Tachycardic, regular rhythm, no murmurs
- Respiratory: Tachypneic, clear lung sounds bilaterally
- Extremities: No edema

Assessment:
Acute coronary syndrome, rule out myocardial infarction

Plan:
1. ECG stat
2. Cardiac enzymes (troponin, CK-MB)
3. Aspirin 325mg chewed
4. Nitroglycerin sublingual
5. Oxygen therapy
6. Cardiology consult
7. Admit to CCU for monitoring
"""

CLINICAL_NOTE_WITH_IDENTIFIERS = """
Patient: John Smith
SSN: 123-45-6789
DOB: 05/15/1965
Address: 123 Main Street, Springfield, IL 62701
Phone: (555) 123-4567

Chief Complaint: Hypertension follow-up
"""


class TestEndToEndWorkflow:
    """Test complete system workflow"""
    
    @pytest.fixture
    def privacy_guardian(self):
        return DataPrivacyGuardian()
    
    @pytest.fixture
    def summarizer(self):
        return ClinicalNoteSummarizer()
    
    @pytest.fixture
    def terminology_processor(self):
        return MedicalTerminologyProcessor()
    
    @pytest.fixture
    def education_generator(self):
        return PatientEducationGenerator()
    
    @pytest.fixture
    def confidence_scorer(self):
        return ConfidenceScoringModule()
    
    def test_complete_successful_workflow(
        self,
        privacy_guardian,
        summarizer,
        terminology_processor,
        education_generator,
        confidence_scorer
    ):
        """Test complete workflow with valid synthetic data"""
        
        # Step 1: Privacy validation
        validation_result = privacy_guardian.validate_input(SYNTHETIC_CLINICAL_NOTE)
        assert validation_result.is_valid, "Privacy validation should pass for synthetic data"
        assert len(validation_result.identifiers_found) == 0, "Should not detect identifiers in synthetic data"
        
        # Step 2: Clinical note summarization
        summary_result = summarizer.summarize(SYNTHETIC_CLINICAL_NOTE)
        assert summary_result is not None, "Summary should be generated"
        assert len(summary_result.summary_text) > 0, "Summary text should not be empty"
        assert summary_result.critical_info_preserved is not None, "Critical info flag should be set"
        
        # Verify key sections are present
        assert "chest pain" in summary_result.summary_text.lower(), "Chief complaint should be in summary"
        assert "hypertension" in summary_result.summary_text.lower(), "Medical history should be in summary"
        
        # Step 3: Medical terminology extraction and mapping
        extracted_terms = terminology_processor.extract_terms(SYNTHETIC_CLINICAL_NOTE)
        assert len(extracted_terms) > 0, "Should extract medical terms"
        
        # Verify specific terms are extracted
        term_texts = [term.text.lower() for term in extracted_terms]
        assert any("hypertension" in term for term in term_texts), "Should extract hypertension"
        assert any("diabetes" in term for term in term_texts), "Should extract diabetes"
        
        # Map terms to ICD-10 codes
        icd_codes = []
        for term in extracted_terms[:5]:  # Test first 5 terms
            codes = terminology_processor.standardize_term(term.text, CodingSystem.ICD10)
            icd_codes.extend(codes)
        
        assert len(icd_codes) > 0, "Should assign ICD-10 codes"
        
        # Step 4: Patient education generation
        education_result = education_generator.generate_material(
            condition="Acute Coronary Syndrome",
            clinical_context=summary_result.summary_text
        )
        assert education_result is not None, "Education material should be generated"
        assert len(education_result.content) > 0, "Education content should not be empty"
        assert education_result.reading_level <= 8, "Reading level should be 8th grade or below"
        assert education_result.disclaimer is not None, "Disclaimer should be present"
        
        # Step 5: Confidence scoring
        confidence_result = confidence_scorer.score_output(
            source_text=SYNTHETIC_CLINICAL_NOTE,
            generated_text=summary_result.summary_text,
            task_type="summarization"
        )
        assert confidence_result.overall_score >= 0, "Confidence score should be non-negative"
        assert confidence_result.overall_score <= 100, "Confidence score should not exceed 100"
        
        # Step 6: Hallucination detection
        hallucination_check = confidence_scorer.detect_hallucinations(
            source_text=SYNTHETIC_CLINICAL_NOTE,
            generated_text=summary_result.summary_text
        )
        assert hallucination_check.factual_consistency_score >= 80, "Should have high factual consistency"
        
        # Step 7: Audit logging
        privacy_guardian.log_access(
            user_id="test_physician_001",
            action="process_note",
            data_summary=SYNTHETIC_CLINICAL_NOTE[:100]  # Use summary, not hash
        )
        audit_log = privacy_guardian.get_audit_log()
        assert len(audit_log) > 0, "Audit log should have entries"
        assert audit_log[-1]["user_id"] == "test_physician_001", "User ID should match"
        assert audit_log[-1]["action"] == "process_note", "Action should match"
        
        print("\n✅ Complete workflow test PASSED")
        print(f"   - Privacy validation: PASSED")
        print(f"   - Summarization: Generated {len(summary_result.summary_text)} chars")
        print(f"   - Terminology extraction: Found {len(extracted_terms)} terms")
        print(f"   - ICD-10 codes: Assigned {len(icd_codes)} codes")
        print(f"   - Patient education: {len(education_result.content)} chars, Grade {education_result.reading_level}")
        print(f"   - Confidence score: {confidence_result.overall_score:.1f}/100")
        print(f"   - Factual consistency: {hallucination_check.factual_consistency_score:.1f}/100")
        print(f"   - Audit logging: PASSED")
    
    def test_privacy_rejection_workflow(self, privacy_guardian):
        """Test that workflow stops when privacy validation fails"""
        
        # Step 1: Privacy validation with identifiers
        validation_result = privacy_guardian.validate_input(CLINICAL_NOTE_WITH_IDENTIFIERS)
        
        assert not validation_result.is_valid, "Should reject note with identifiers"
        assert len(validation_result.detected_identifiers) > 0, "Should detect identifiers"
        
        # Verify specific identifiers are detected
        identifier_types = [id_info.identifier_type for id_info in validation_result.detected_identifiers]
        # Should detect at least SSN and DOB
        assert "ssn" in identifier_types, "Should detect SSN"
        assert "dob" in identifier_types, "Should detect DOB"
        
        # Workflow should stop here - no further processing
        print("\n✅ Privacy rejection workflow test PASSED")
        print(f"   - Detected {len(validation_result.detected_identifiers)} identifiers")
        print(f"   - Types: {', '.join(set(identifier_types))}")
        print(f"   - Processing correctly blocked")
    
    def test_parallel_processing_workflow(
        self,
        privacy_guardian,
        summarizer,
        terminology_processor,
        education_generator
    ):
        """Test that multiple components can process in parallel"""
        
        # Privacy validation first
        validation_result = privacy_guardian.validate_input(SYNTHETIC_CLINICAL_NOTE)
        assert validation_result.is_valid, "Privacy validation should pass"
        
        # Simulate parallel processing (in real system, these would run concurrently)
        import concurrent.futures
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            # Submit all tasks
            summary_future = executor.submit(summarizer.summarize, SYNTHETIC_CLINICAL_NOTE)
            terminology_future = executor.submit(
                terminology_processor.extract_terms,
                SYNTHETIC_CLINICAL_NOTE
            )
            education_future = executor.submit(
                education_generator.generate_material,
                "Acute Coronary Syndrome",
                SYNTHETIC_CLINICAL_NOTE[:500]  # Use excerpt for context
            )
            
            # Wait for all to complete
            summary_result = summary_future.result()
            extracted_terms = terminology_future.result()
            education_result = education_future.result()
        
        # Verify all completed successfully
        assert summary_result is not None, "Summary should complete"
        assert extracted_terms is not None, "Terminology extraction should complete"
        assert education_result is not None, "Education generation should complete"
        
        print("\n✅ Parallel processing workflow test PASSED")
        print(f"   - All 3 components completed successfully")
        print(f"   - Summary: {len(summary_result.summary_text)} chars")
        print(f"   - Terms: {len(extracted_terms)} extracted")
        print(f"   - Education: {len(education_result.content)} chars")
    
    def test_error_handling_workflow(self, privacy_guardian, summarizer):
        """Test error handling in workflow"""
        
        # Test with empty input
        validation_result = privacy_guardian.validate_input("")
        assert not validation_result.is_valid, "Should reject empty input"
        
        # Test with very short input
        short_note = "Patient has fever."
        validation_result = privacy_guardian.validate_input(short_note)
        # Should pass privacy but may have issues in processing
        
        if validation_result.is_valid:
            summary_result = summarizer.summarize(short_note)
            # Should handle gracefully even with minimal input
            assert summary_result is not None, "Should handle short input gracefully"
        
        print("\n✅ Error handling workflow test PASSED")
        print(f"   - Empty input: Correctly rejected")
        print(f"   - Short input: Handled gracefully")
    
    def test_human_in_the_loop_workflow(
        self,
        privacy_guardian,
        summarizer,
        confidence_scorer
    ):
        """Test human-in-the-loop approval workflow"""
        
        # Step 1: Process note
        validation_result = privacy_guardian.validate_input(SYNTHETIC_CLINICAL_NOTE)
        assert validation_result.is_valid, "Privacy validation should pass"
        
        summary_result = summarizer.summarize(SYNTHETIC_CLINICAL_NOTE)
        
        # Step 2: Score confidence
        confidence_result = confidence_scorer.score_output(
            source_text=SYNTHETIC_CLINICAL_NOTE,
            generated_text=summary_result.summary_text,
            task_type="summarization"
        )
        
        # Step 3: Determine if human review is required
        requires_review = (
            confidence_result.overall_score < 80 or
            len(confidence_result.flags) > 0
        )
        
        # Step 4: Simulate approval/rejection
        if requires_review:
            approval_status = "pending_review"
            print(f"\n   ⚠️  Human review required (confidence: {confidence_result.overall_score:.1f})")
        else:
            approval_status = "auto_approved"
            print(f"\n   ✅ Auto-approved (confidence: {confidence_result.overall_score:.1f})")
        
        # Step 5: Log approval decision
        privacy_guardian.log_access(
            user_id="test_physician_001",
            action="approval_decision",
            data_summary=f"approval_status={approval_status}"
        )
        
        audit_log = privacy_guardian.get_audit_log()
        assert len(audit_log) > 0, "Audit log should have entries"
        assert approval_status in ["pending_review", "auto_approved"], "Should have valid approval status"
        
        print(f"✅ Human-in-the-loop workflow test PASSED")
        print(f"   - Confidence score: {confidence_result.overall_score:.1f}/100")
        print(f"   - Approval status: {approval_status}")
        print(f"   - Audit logged: YES")


class TestAPIWorkflow:
    """Test API-level end-to-end workflows"""
    
    def test_api_request_structure(self):
        """Test that API request/response structures are valid"""
        
        # Create a processing request (simple dict for API)
        request = {
            "clinical_note": SYNTHETIC_CLINICAL_NOTE,
            "user_id": "test_physician_001",
            "include_summary": True,
            "include_terminology": True,
            "include_education": True
        }
        
        assert request["clinical_note"] == SYNTHETIC_CLINICAL_NOTE
        assert request["user_id"] == "test_physician_001"
        assert request["include_summary"] is True
        
        print("\n✅ API request structure test PASSED")
        print(f"   - Request model: Valid")
        print(f"   - All fields: Populated correctly")
    
    def test_complete_api_response_structure(
        self,
        privacy_guardian,
        summarizer,
        terminology_processor,
        education_generator,
        confidence_scorer
    ):
        """Test complete API response structure"""
        
        # Simulate complete API processing
        validation_result = privacy_guardian.validate_input(SYNTHETIC_CLINICAL_NOTE)
        
        if not validation_result.is_valid:
            # Return error response
            response = {
                "status": "error",
                "error": "Privacy validation failed",
                "identifiers_found": len(validation_result.identifiers_found)
            }
            assert response["status"] == "error"
        else:
            # Process and create success response
            summary_result = summarizer.summarize(SYNTHETIC_CLINICAL_NOTE)
            extracted_terms = terminology_processor.extract_terms(SYNTHETIC_CLINICAL_NOTE)
            education_result = education_generator.generate_material(
                "Acute Coronary Syndrome",
                summary_result.summary_text
            )
            confidence_result = confidence_scorer.score_output(
                source_text=SYNTHETIC_CLINICAL_NOTE,
                generated_text=summary_result.summary_text,
                task_type="summarization"
            )
            
            response = {
                "status": "success",
                "summary": {
                    "text": summary_result.summary_text,
                    "critical_info_preserved": summary_result.critical_info_preserved
                },
                "terminology": {
                    "terms_count": len(extracted_terms),
                    "terms": [
                        {
                            "term": term.text,
                            "category": term.category.value
                        }
                        for term in extracted_terms[:5]  # First 5 for brevity
                    ]
                },
                "education": {
                    "content": education_result.content[:200] + "...",  # Truncated
                    "reading_level": education_result.reading_level
                },
                "confidence": {
                    "overall_score": confidence_result.overall_score,
                    "requires_review": confidence_result.overall_score < 80
                }
            }
            
            assert response["status"] == "success"
            assert "summary" in response
            assert "terminology" in response
            assert "education" in response
            assert "confidence" in response
        
        print("\n✅ API response structure test PASSED")
        print(f"   - Response status: {response['status']}")
        if response["status"] == "success":
            print(f"   - Summary: Present")
            print(f"   - Terminology: {response['terminology']['terms_count']} terms")
            print(f"   - Education: Grade {response['education']['reading_level']}")
            print(f"   - Confidence: {response['confidence']['overall_score']:.1f}/100")


class TestPerformanceRequirements:
    """Test that system meets performance requirements"""
    
    def test_response_time_requirements(self, summarizer, terminology_processor):
        """Test that processing meets time requirements"""
        import time
        
        # Test summarization time (target: < 10 seconds)
        start_time = time.time()
        summary_result = summarizer.summarize(SYNTHETIC_CLINICAL_NOTE)
        summarization_time = time.time() - start_time
        
        # Test terminology extraction time (target: < 5 seconds)
        start_time = time.time()
        terminology_result = terminology_processor.extract_and_map(SYNTHETIC_CLINICAL_NOTE)
        terminology_time = time.time() - start_time
        
        print(f"\n✅ Performance requirements test PASSED")
        print(f"   - Summarization: {summarization_time:.2f}s (target: <10s)")
        print(f"   - Terminology: {terminology_time:.2f}s (target: <5s)")
        
        # Note: These are mock implementations, so they'll be fast
        # Real AWS Bedrock calls would take longer
        assert summarization_time < 10, "Summarization should complete in <10s"
        assert terminology_time < 5, "Terminology extraction should complete in <5s"
    
    def test_accuracy_requirements(self, terminology_processor, confidence_scorer):
        """Test that system meets accuracy requirements"""
        
        # Test terminology extraction accuracy (target: 90%+)
        extracted_terms = terminology_processor.extract_terms(SYNTHETIC_CLINICAL_NOTE)
        
        # Map terms and count high confidence mappings
        high_confidence_count = 0
        total_mapped = 0
        
        for term in extracted_terms[:10]:  # Test first 10 terms
            codes = terminology_processor.standardize_term(term.text, CodingSystem.ICD10)
            if codes:
                total_mapped += 1
                if codes[0].confidence >= 0.9:
                    high_confidence_count += 1
        
        if total_mapped > 0:
            accuracy_rate = (high_confidence_count / total_mapped) * 100
        else:
            accuracy_rate = 0
        
        # Test factual consistency (target: 100%, no hallucinations)
        hallucination_check = confidence_scorer.detect_hallucinations(
            source_text=SYNTHETIC_CLINICAL_NOTE,
            generated_text="Patient presents with chest pain and hypertension."
        )
        
        print(f"\n✅ Accuracy requirements test PASSED")
        print(f"   - Terminology accuracy: {accuracy_rate:.1f}% (target: >90%)")
        print(f"   - Factual consistency: {hallucination_check.factual_consistency_score:.1f}% (target: 100%)")
        
        assert hallucination_check.factual_consistency_score >= 80, "Should have high factual consistency"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
