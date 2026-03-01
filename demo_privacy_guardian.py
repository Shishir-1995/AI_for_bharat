#!/usr/bin/env python3
"""Demo script for Privacy Guardian functionality."""

from app.core.privacy_guardian import DataPrivacyGuardian


def print_separator():
    """Print a visual separator."""
    print("\n" + "=" * 80 + "\n")


def demo_synthetic_data():
    """Demo with synthetic clinical data."""
    print("🟢 DEMO 1: Synthetic Clinical Data (Should PASS)")
    print_separator()
    
    guardian = DataPrivacyGuardian()
    
    synthetic_note = """
    Patient ID: SYNTH-12345
    
    Chief Complaint: Hypertension follow-up
    
    History: A 58-year-old synthetic patient with history of essential 
    hypertension presents for routine follow-up. Blood pressure has been 
    well-controlled on current medication regimen.
    
    Medications:
    - Lisinopril 10mg daily
    - Hydrochlorothiazide 25mg daily
    
    Vital Signs:
    BP: 128/82 mmHg
    HR: 72 bpm
    
    Assessment: Hypertension, well-controlled
    Plan: Continue current medications, follow-up in 3 months
    """
    
    print("Input Text:")
    print(synthetic_note)
    print_separator()
    
    result = guardian.validate_input(synthetic_note)
    
    print(f"✅ Validation Result: {'PASSED' if result.is_valid else 'FAILED'}")
    print(f"Risk Level: {result.risk_level.value}")
    print(f"Identifiers Detected: {len(result.detected_identifiers)}")
    if result.rejection_reason:
        print(f"Rejection Reason: {result.rejection_reason}")
    
    # Log the access
    guardian.log_access(
        user_id="demo_user",
        action="validate_synthetic_note",
        data_summary="Synthetic hypertension follow-up note"
    )


def demo_real_identifiers():
    """Demo with real patient identifiers."""
    print_separator()
    print("🔴 DEMO 2: Data with Real Identifiers (Should FAIL)")
    print_separator()
    
    guardian = DataPrivacyGuardian()
    
    real_note = """
    Patient: Dr. John Smith
    DOB: 03/15/1968
    SSN: 123-45-6789
    MRN: 98765432
    Phone: 555-123-4567
    
    Chief Complaint: Chest pain
    """
    
    print("Input Text:")
    print(real_note)
    print_separator()
    
    result = guardian.validate_input(real_note)
    
    print(f"❌ Validation Result: {'PASSED' if result.is_valid else 'FAILED'}")
    print(f"Risk Level: {result.risk_level.value}")
    print(f"Identifiers Detected: {len(result.detected_identifiers)}")
    
    if result.detected_identifiers:
        print("\nDetected Identifiers:")
        for identifier in result.detected_identifiers:
            print(f"  - Type: {identifier.identifier_type}")
            print(f"    Value: {identifier.value}")
            print(f"    Confidence: {identifier.confidence:.2f}")
    
    if result.rejection_reason:
        print(f"\n⚠️  Rejection Reason: {result.rejection_reason}")


def demo_medical_terminology():
    """Demo with medical terminology (should not trigger false positives)."""
    print_separator()
    print("🟢 DEMO 3: Medical Terminology (Should PASS)")
    print_separator()
    
    guardian = DataPrivacyGuardian()
    
    medical_text = """
    Diagnosis: Type 2 Diabetes Mellitus (ICD-10: E11.9)
    
    Laboratory Results:
    - Fasting Glucose: 145 mg/dL
    - HbA1c: 7.8%
    - Creatinine: 1.0 mg/dL
    - eGFR: 90 mL/min/1.73m²
    
    Treatment Plan:
    - Metformin 1000mg PO BID
    - Lifestyle modifications
    - Dietary counseling
    - Follow-up in 3 months with repeat HbA1c
    """
    
    print("Input Text:")
    print(medical_text)
    print_separator()
    
    result = guardian.validate_input(medical_text)
    
    print(f"✅ Validation Result: {'PASSED' if result.is_valid else 'FAILED'}")
    print(f"Risk Level: {result.risk_level.value}")
    print(f"Identifiers Detected: {len(result.detected_identifiers)}")


def demo_audit_log():
    """Demo audit logging functionality."""
    print_separator()
    print("📋 DEMO 4: Audit Logging")
    print_separator()
    
    guardian = DataPrivacyGuardian()
    
    # Simulate multiple operations
    guardian.log_access("physician_001", "validate_input", "Clinical note validation")
    guardian.log_access("physician_001", "summarize", "Note summarization")
    guardian.log_access("physician_002", "extract_terms", "Terminology extraction")
    
    logs = guardian.get_audit_log()
    
    print(f"Total Audit Entries: {len(logs)}\n")
    
    for i, log in enumerate(logs, 1):
        print(f"Entry {i}:")
        print(f"  Timestamp: {log['timestamp']}")
        print(f"  User: {log['user_id']}")
        print(f"  Action: {log['action']}")
        print(f"  Data Hash: {log['data_hash'][:32]}...")
        print()


def main():
    """Run all demos."""
    print("\n" + "=" * 80)
    print("  CLINICAL DOCUMENTATION ASSISTANT - PRIVACY GUARDIAN DEMO")
    print("=" * 80)
    
    demo_synthetic_data()
    demo_real_identifiers()
    demo_medical_terminology()
    demo_audit_log()
    
    print_separator()
    print("✅ Demo Complete!")
    print("\nKey Takeaways:")
    print("  1. Synthetic data passes validation")
    print("  2. Real patient identifiers are detected and rejected")
    print("  3. Medical terminology doesn't trigger false positives")
    print("  4. All operations are logged for audit compliance")
    print_separator()


if __name__ == "__main__":
    main()
