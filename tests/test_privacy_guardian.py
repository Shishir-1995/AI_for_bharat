"""Unit tests for Data Privacy Guardian."""

import pytest
from app.core.privacy_guardian import DataPrivacyGuardian
from app.models.data_models import RiskLevel


class TestDataPrivacyGuardian:
    """Test suite for DataPrivacyGuardian class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.guardian = DataPrivacyGuardian()
    
    def test_detect_ssn(self):
        """Test SSN detection."""
        text = "Patient SSN: 123-45-6789"
        identifiers = self.guardian.detect_identifiers(text)
        
        assert len(identifiers) > 0
        assert any(i.identifier_type == "ssn" for i in identifiers)
    
    def test_detect_mrn(self):
        """Test MRN detection."""
        text = "MRN: 12345678"
        identifiers = self.guardian.detect_identifiers(text)
        
        assert len(identifiers) > 0
        assert any(i.identifier_type == "mrn" for i in identifiers)
    
    def test_detect_phone(self):
        """Test phone number detection."""
        text = "Contact: 555-123-4567"
        identifiers = self.guardian.detect_identifiers(text)
        
        assert len(identifiers) > 0
        assert any(i.identifier_type == "phone" for i in identifiers)
    
    def test_detect_dob(self):
        """Test date of birth detection."""
        text = "DOB: 01/15/1980"
        identifiers = self.guardian.detect_identifiers(text)
        
        assert len(identifiers) > 0
        assert any(i.identifier_type == "dob" for i in identifiers)
    
    def test_detect_name_with_title(self):
        """Test name detection with title."""
        text = "Dr. John Smith examined the patient"
        identifiers = self.guardian.detect_identifiers(text)
        
        assert len(identifiers) > 0
        assert any(i.identifier_type == "name" for i in identifiers)
    
    def test_detect_address(self):
        """Test address detection."""
        text = "Lives at 123 Main Street"
        identifiers = self.guardian.detect_identifiers(text)
        
        assert len(identifiers) > 0
        assert any(i.identifier_type == "address" for i in identifiers)
    
    def test_detect_aadhaar(self):
        """Test Aadhaar number detection."""
        text = "Aadhaar: 1234 5678 9012"
        identifiers = self.guardian.detect_identifiers(text)
        
        assert len(identifiers) > 0
        assert any(i.identifier_type == "aadhaar" for i in identifiers)
    
    def test_validate_clean_synthetic_data(self):
        """Test validation of clean synthetic data."""
        text = "Patient presents with hypertension and diabetes. BP: 140/90."
        result = self.guardian.validate_input(text)
        
        assert result.is_valid is True
        assert result.risk_level == RiskLevel.NONE
        assert result.rejection_reason is None
    
    def test_validate_data_with_identifiers(self):
        """Test validation rejects data with identifiers."""
        text = "Patient John Doe, SSN: 123-45-6789, MRN: 12345678"
        result = self.guardian.validate_input(text)
        
        assert result.is_valid is False
        assert result.risk_level in [RiskLevel.MEDIUM, RiskLevel.HIGH]
        assert result.rejection_reason is not None
        assert "synthetic data" in result.rejection_reason.lower()
    
    def test_validate_single_low_confidence_detection(self):
        """Test that single low-confidence detection may pass."""
        text = "The patient was seen by the attending physician."
        result = self.guardian.validate_input(text)
        
        # Should either pass or have low risk
        if not result.is_valid:
            assert result.risk_level == RiskLevel.LOW
    
    def test_log_access(self):
        """Test audit logging."""
        self.guardian.log_access(
            user_id="user123",
            action="summarize",
            data_summary="Clinical note about hypertension"
        )
        
        logs = self.guardian.get_audit_log()
        assert len(logs) == 1
        assert logs[0]["user_id"] == "user123"
        assert logs[0]["action"] == "summarize"
        assert "timestamp" in logs[0]
        assert "data_hash" in logs[0]
    
    def test_multiple_audit_entries(self):
        """Test multiple audit log entries."""
        self.guardian.log_access("user1", "action1", "data1")
        self.guardian.log_access("user2", "action2", "data2")
        
        logs = self.guardian.get_audit_log()
        assert len(logs) == 2
        assert logs[0]["user_id"] == "user1"
        assert logs[1]["user_id"] == "user2"
    
    def test_edge_case_empty_text(self):
        """Test with empty text."""
        result = self.guardian.validate_input("")
        assert result.is_valid is True
        assert result.risk_level == RiskLevel.NONE
    
    def test_edge_case_very_long_text(self):
        """Test with very long text."""
        text = "Patient presents with symptoms. " * 1000
        result = self.guardian.validate_input(text)
        assert result.is_valid is True
    
    def test_partial_ssn_not_detected(self):
        """Test that partial SSN patterns don't trigger false positives."""
        text = "The test showed 123 units and 45 markers"
        identifiers = self.guardian.detect_identifiers(text)
        
        # Should not detect SSN in this case
        ssn_detections = [i for i in identifiers if i.identifier_type == "ssn"]
        assert len(ssn_detections) == 0
