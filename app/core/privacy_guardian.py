"""Data Privacy Guardian - Ensures only synthetic data is processed."""

import re
import hashlib
from typing import List
from datetime import datetime
from config.logging_config import logger
from app.models.data_models import (
    DetectedIdentifier,
    PrivacyValidationResult,
    RiskLevel
)


class DataPrivacyGuardian:
    """Validates input data and prevents processing of real patient information."""
    
    # Regex patterns for identifier detection
    PATTERNS = {
        "name": [
            r'\b(?:Dr\.|Mr\.|Mrs\.|Ms\.)\s+[A-Z][a-z]+\s+[A-Z][a-z]+\b',
            r'\b[A-Z][a-z]+\s+[A-Z][a-z]+\s+(?:MD|DO|RN|NP)\b',
        ],
        "ssn": [
            r'\b\d{3}-\d{2}-\d{4}\b',
            r'\b\d{9}\b',
        ],
        "mrn": [
            r'\bMRN[:\s]*\d{6,10}\b',
            r'\b(?:Medical Record|Patient ID)[:\s]*\d{6,10}\b',
        ],
        "dob": [
            r'\b(?:DOB|Date of Birth)[:\s]*\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',
            r'\b\d{1,2}[/-]\d{1,2}[/-]\d{4}\b',
        ],
        "phone": [
            r'\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b',
            r'\b\(\d{3}\)\s*\d{3}[-.\s]?\d{4}\b',
        ],
        "address": [
            r'\b\d+\s+[A-Z][a-z]+\s+(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Lane|Ln|Drive|Dr|Court|Ct)\b',
        ],
        "aadhaar": [
            r'\b\d{4}\s\d{4}\s\d{4}\b',
            r'\b\d{12}\b',
        ],
    }
    
    def __init__(self):
        """Initialize the Data Privacy Guardian."""
        self.audit_log = []
    
    def detect_identifiers(self, text: str) -> List[DetectedIdentifier]:
        """
        Detect potential patient identifiers in text.
        
        Args:
            text: Input text to scan
            
        Returns:
            List of detected identifiers
        """
        detected = []
        
        for identifier_type, patterns in self.PATTERNS.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    detected.append(DetectedIdentifier(
                        identifier_type=identifier_type,
                        value=match.group(),
                        position=match.start(),
                        confidence=0.8  # Base confidence for regex matches
                    ))
        
        # Additional heuristic checks
        detected.extend(self._detect_names_heuristic(text))
        
        return detected
    
    def _detect_names_heuristic(self, text: str) -> List[DetectedIdentifier]:
        """
        Use heuristics to detect potential names.
        
        Args:
            text: Input text
            
        Returns:
            List of detected name identifiers
        """
        detected = []
        
        # Look for capitalized words that might be names
        # Pattern: Two consecutive capitalized words not at sentence start
        pattern = r'(?<=[.!?]\s)(?:[A-Z][a-z]+\s+){1,2}[A-Z][a-z]+'
        matches = re.finditer(pattern, text)
        
        for match in matches:
            # Lower confidence for heuristic matches
            detected.append(DetectedIdentifier(
                identifier_type="name",
                value=match.group(),
                position=match.start(),
                confidence=0.5
            ))
        
        return detected
    
    def validate_input(self, input_text: str) -> PrivacyValidationResult:
        """
        Validate that input contains no real patient identifiers.
        
        Args:
            input_text: Text to validate
            
        Returns:
            PrivacyValidationResult with validation status
        """
        logger.info("Validating input for privacy compliance")
        
        # Detect identifiers
        detected_identifiers = self.detect_identifiers(input_text)
        
        # Determine risk level based on detections
        if not detected_identifiers:
            risk_level = RiskLevel.NONE
            is_valid = True
            rejection_reason = None
        elif len(detected_identifiers) == 1 and detected_identifiers[0].confidence < 0.6:
            risk_level = RiskLevel.LOW
            is_valid = True
            rejection_reason = None
        elif len(detected_identifiers) <= 2:
            risk_level = RiskLevel.MEDIUM
            is_valid = False
            rejection_reason = "Potential patient identifiers detected. This system only processes synthetic data."
        else:
            risk_level = RiskLevel.HIGH
            is_valid = False
            rejection_reason = "Multiple patient identifiers detected. This system only processes synthetic data."
        
        # Log high-confidence detections
        high_confidence_detections = [
            d for d in detected_identifiers if d.confidence >= 0.7
        ]
        
        if high_confidence_detections:
            logger.warning(
                f"Privacy validation failed: {len(high_confidence_detections)} "
                f"high-confidence identifiers detected"
            )
            is_valid = False
            if not rejection_reason:
                rejection_reason = "Real patient identifiers detected. This system only processes synthetic data."
        
        result = PrivacyValidationResult(
            is_valid=is_valid,
            detected_identifiers=detected_identifiers,
            risk_level=risk_level,
            rejection_reason=rejection_reason
        )
        
        logger.info(
            f"Privacy validation complete: valid={is_valid}, "
            f"risk_level={risk_level.value}, "
            f"detections={len(detected_identifiers)}"
        )
        
        return result
    
    def log_access(
        self,
        user_id: str,
        action: str,
        data_summary: str
    ) -> None:
        """
        Log data processing activity for audit trail.
        
        Args:
            user_id: User performing the action
            action: Action being performed
            data_summary: Summary of data (not raw data)
        """
        # Create hash of data summary for audit
        data_hash = hashlib.sha256(data_summary.encode()).hexdigest()
        
        audit_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "user_id": user_id,
            "action": action,
            "data_hash": data_hash,
            "data_length": len(data_summary)
        }
        
        self.audit_log.append(audit_entry)
        
        logger.info(
            f"Audit log entry created: user={user_id}, action={action}, "
            f"data_hash={data_hash[:16]}..."
        )
    
    def get_audit_log(self) -> List[dict]:
        """
        Retrieve audit log entries.
        
        Returns:
            List of audit log entries
        """
        return self.audit_log.copy()
