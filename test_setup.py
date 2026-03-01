"""Quick test script to verify basic setup."""

import sys

def test_imports():
    """Test that all core modules can be imported."""
    print("Testing imports...")
    
    try:
        from app.models.data_models import SummaryResult, MedicalTerm
        print("✓ Data models imported successfully")
    except Exception as e:
        print(f"✗ Data models import failed: {e}")
        return False
    
    try:
        from app.core.privacy_guardian import DataPrivacyGuardian
        print("✓ Privacy Guardian imported successfully")
    except Exception as e:
        print(f"✗ Privacy Guardian import failed: {e}")
        return False
    
    try:
        from app.core.confidence_scoring import ConfidenceScoringModule
        print("✓ Confidence Scoring imported successfully")
    except Exception as e:
        print(f"✗ Confidence Scoring import failed: {e}")
        return False
    
    try:
        from config.settings import settings
        print(f"✓ Settings loaded successfully (env: {settings.environment})")
    except Exception as e:
        print(f"✗ Settings import failed: {e}")
        return False
    
    return True


def test_privacy_guardian():
    """Test Privacy Guardian basic functionality."""
    print("\nTesting Privacy Guardian...")
    
    try:
        from app.core.privacy_guardian import DataPrivacyGuardian
        
        guardian = DataPrivacyGuardian()
        
        # Test with clean synthetic data
        clean_text = "Patient presents with hypertension and diabetes. BP: 140/90."
        result = guardian.validate_input(clean_text)
        
        if result.is_valid:
            print("✓ Clean synthetic data validated successfully")
        else:
            print("✗ Clean data incorrectly rejected")
            return False
        
        # Test with identifiers
        dirty_text = "Patient John Doe, SSN: 123-45-6789"
        result = guardian.validate_input(dirty_text)
        
        if not result.is_valid:
            print("✓ Data with identifiers correctly rejected")
        else:
            print("✗ Data with identifiers incorrectly accepted")
            return False
        
        return True
    except Exception as e:
        print(f"✗ Privacy Guardian test failed: {e}")
        return False


def test_confidence_scoring():
    """Test Confidence Scoring basic functionality."""
    print("\nTesting Confidence Scoring...")
    
    try:
        from app.core.confidence_scoring import ConfidenceScoringModule
        from app.models.data_models import TaskType
        
        scorer = ConfidenceScoringModule()
        
        source = "Patient has diabetes and hypertension. Taking metformin 500mg."
        output = "Patient diagnosed with diabetes and hypertension. Medication: metformin."
        
        result = scorer.score_output(source, output, TaskType.SUMMARIZATION)
        
        if 0.0 <= result.overall_score <= 1.0:
            print(f"✓ Confidence scoring works (score: {result.overall_score:.2f})")
        else:
            print(f"✗ Invalid confidence score: {result.overall_score}")
            return False
        
        return True
    except Exception as e:
        print(f"✗ Confidence Scoring test failed: {e}")
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("Clinical Documentation Assistant - Setup Verification")
    print("=" * 60)
    
    all_passed = True
    
    if not test_imports():
        all_passed = False
    
    if not test_privacy_guardian():
        all_passed = False
    
    if not test_confidence_scoring():
        all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✓ All tests passed! Setup is working correctly.")
        print("\nNext steps:")
        print("1. Set up .env file with AWS credentials")
        print("2. Install dependencies: pip install -r requirements.txt")
        print("3. Run API server: python app/api/main.py")
        return 0
    else:
        print("✗ Some tests failed. Please check the errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
