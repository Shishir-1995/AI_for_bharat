"""Integration tests for Privacy Guardian with realistic scenarios."""

import pytest
from app.core.privacy_guardian import DataPrivacyGuardian
from app.models.data_models import RiskLevel


class TestPrivacyGuardianIntegration:
    """Integration tests with realistic clinical scenarios."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.guardian = DataPrivacyGuardian()
    
    def test_synthetic_clinical_note_passes(self):
        """Test that a realistic synthetic clinical note passes validation."""
        synthetic_note = """
        Patient ID: SYNTH-001
        
        Chief Complaint: Chest pain
        
        History of Present Illness:
        A 55-year-old synthetic patient presents with substernal chest pain 
        radiating to left arm. Pain started 2 hours ago while climbing stairs.
        Associated with shortness of breath and diaphoresis.
        
        Past Medical History:
        - Hypertension (diagnosed 2015)
        - Type 2 Diabetes Mellitus
        - Hyperlipidemia
        
        Medications:
        - Lisinopril 10mg daily
        - Metformin 1000mg twice daily
        - Atorvastatin 40mg daily
        
        Vital Signs:
        BP: 145/92 mmHg
        HR: 98 bpm
        RR: 20/min
        Temp: 98.6°F
        SpO2: 96% on room air
        
        Assessment:
        Acute coronary syndrome, rule out myocardial infarction
        
        Plan:
        - ECG performed
        - Cardiac enzymes ordered
        - Aspirin 325mg given
        - Admit to cardiac care unit for monitoring
        """
        
        result = self.guardian.validate_input(synthetic_note)
        
        assert result.is_valid is True
        assert result.risk_level == RiskLevel.NONE
        assert len(result.detected_identifiers) == 0
    
    def test_note_with_real_identifiers_rejected(self):
        """Test that note with real identifiers is rejected."""
        real_note = """
        Patient: John Smith
        DOB: 03/15/1968
        SSN: 123-45-6789
        MRN: 98765432
        Phone: 555-123-4567
        Address: 123 Main Street
        
        Chief Complaint: Hypertension follow-up
        """
        
        result = self.guardian.validate_input(real_note)
        
        assert result.is_valid is False
        assert result.risk_level in [RiskLevel.MEDIUM, RiskLevel.HIGH]
        assert result.rejection_reason is not None
        assert "synthetic data" in result.rejection_reason.lower()
        assert len(result.detected_identifiers) >= 3
    
    def test_medical_terminology_not_flagged(self):
        """Test that medical terminology doesn't trigger false positives."""
        medical_text = """
        Diagnosis: Essential hypertension (ICD-10: I10)
        
        The patient presents with elevated blood pressure readings.
        Laboratory values show:
        - Sodium: 140 mEq/L
        - Potassium: 4.2 mEq/L
        - Creatinine: 1.1 mg/dL
        - eGFR: 85 mL/min/1.73m²
        
        Medications prescribed:
        - Amlodipine 5mg PO daily
        - Hydrochlorothiazide 25mg PO daily
        
        Follow-up in 4 weeks for blood pressure recheck.
        """
        
        result = self.guardian.validate_input(medical_text)
        
        assert result.is_valid is True
        assert result.risk_level == RiskLevel.NONE
    
    def test_audit_trail_complete_workflow(self):
        """Test complete audit trail for a workflow."""
        # Simulate a complete workflow
        self.guardian.log_access(
            user_id="physician_001",
            action="validate_input",
            data_summary="Clinical note validation"
        )
        
        self.guardian.log_access(
            user_id="physician_001",
            action="summarize",
            data_summary="Clinical note summarization"
        )
        
        self.guardian.log_access(
            user_id="physician_001",
            action="extract_terminology",
            data_summary="Medical terminology extraction"
        )
        
        logs = self.guardian.get_audit_log()
        
        assert len(logs) == 3
        assert all(log["user_id"] == "physician_001" for log in logs)
        assert logs[0]["action"] == "validate_input"
        assert logs[1]["action"] == "summarize"
        assert logs[2]["action"] == "extract_terminology"
        
        # Verify all logs have required fields
        for log in logs:
            assert "timestamp" in log
            assert "data_hash" in log
            assert "data_length" in log
    
    def test_edge_case_numbers_in_medical_context(self):
        """Test that numbers in medical context don't trigger false SSN detection."""
        text = """
        Lab Results:
        - WBC: 7.5 x 10^9/L
        - Hemoglobin: 14.2 g/dL
        - Platelets: 250 x 10^9/L
        - Glucose: 105 mg/dL
        
        Vital signs measured at 0800, 1200, and 1600 hours.
        Patient received 500 mL normal saline over 2 hours.
        """
        
        result = self.guardian.validate_input(text)
        
        # Should not detect SSN in medical numbers
        ssn_detections = [
            i for i in result.detected_identifiers 
            if i.identifier_type == "ssn"
        ]
        assert len(ssn_detections) == 0
    
    def test_international_format_detection(self):
        """Test detection of international identifier formats."""
        text = """
        Patient Aadhaar: 1234 5678 9012
        Contact: +91-9876543210
        """
        
        result = self.guardian.validate_input(text)
        
        assert result.is_valid is False
        assert len(result.detected_identifiers) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
