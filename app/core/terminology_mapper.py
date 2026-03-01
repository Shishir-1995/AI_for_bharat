"""Medical Terminology Processor - Extracts and standardizes medical terms."""

import re
from typing import List, Dict
from config.logging_config import logger
from app.services.bedrock_client import BedrockClient
from app.models.data_models import (
    MedicalTerm,
    StandardizedCode,
    AlternativeCode,
    TermCategory,
    CodingSystem
)


class MedicalTerminologyProcessor:
    """Extracts medical terms and maps them to standardized coding systems."""
    
    # Common medical term patterns
    TERM_PATTERNS = {
        TermCategory.DIAGNOSIS: [
            r'\b(?:diagnosis|diagnosed with|condition)[:\s]+([A-Za-z\s]+)',
            r'\b([a-z\s]+(?:disease|syndrome|disorder|itis|osis))\b',
        ],
        TermCategory.MEDICATION: [
            r'\b([A-Z][a-z]+(?:in|ol|ide|ate|one|pril|sartan))\b',
            r'(?:medication|drug|prescription)[:\s]+([A-Za-z]+)',
        ],
        TermCategory.PROCEDURE: [
            r'\b([a-z\s]+(?:ectomy|otomy|oscopy|plasty|graphy))\b',
            r'(?:procedure|surgery|operation)[:\s]+([A-Za-z\s]+)',
        ],
        TermCategory.VITAL_SIGN: [
            r'\b(blood pressure|BP|heart rate|HR|temperature|temp|respiratory rate|RR|oxygen saturation|SpO2)\b',
        ],
        TermCategory.ALLERGY: [
            r'(?:allergy|allergic to)[:\s]+([A-Za-z\s]+)',
        ]
    }
    
    # Mock ICD-10 and SNOMED CT mappings (in production, use actual databases)
    ICD10_MAPPINGS = {
        "hypertension": ("I10", "Essential (primary) hypertension", 0.95),
        "diabetes": ("E11.9", "Type 2 diabetes mellitus without complications", 0.90),
        "diabetes mellitus": ("E11.9", "Type 2 diabetes mellitus without complications", 0.95),
        "type 2 diabetes": ("E11.9", "Type 2 diabetes mellitus without complications", 0.98),
        "asthma": ("J45.909", "Unspecified asthma, uncomplicated", 0.92),
        "pneumonia": ("J18.9", "Pneumonia, unspecified organism", 0.88),
        "copd": ("J44.9", "Chronic obstructive pulmonary disease, unspecified", 0.93),
        "heart failure": ("I50.9", "Heart failure, unspecified", 0.90),
        "myocardial infarction": ("I21.9", "Acute myocardial infarction, unspecified", 0.95),
        "stroke": ("I63.9", "Cerebral infarction, unspecified", 0.88),
        "depression": ("F32.9", "Major depressive disorder, single episode, unspecified", 0.85),
    }
    
    SNOMED_MAPPINGS = {
        "hypertension": ("38341003", "Hypertensive disorder", 0.95),
        "diabetes": ("73211009", "Diabetes mellitus", 0.92),
        "diabetes mellitus": ("73211009", "Diabetes mellitus", 0.96),
        "asthma": ("195967001", "Asthma", 0.94),
        "pneumonia": ("233604007", "Pneumonia", 0.90),
        "copd": ("13645005", "Chronic obstructive lung disease", 0.93),
    }
    
    def __init__(self):
        """Initialize the Medical Terminology Processor."""
        self.bedrock_client = BedrockClient()
    
    def extract_terms(
        self,
        clinical_text: str
    ) -> List[MedicalTerm]:
        """
        Extract medical terms from clinical text.
        
        Args:
            clinical_text: Input clinical text
            
        Returns:
            List of MedicalTerm objects
        """
        logger.info("Extracting medical terms from clinical text")
        
        extracted_terms = []
        
        # Extract terms by category using regex patterns
        for category, patterns in self.TERM_PATTERNS.items():
            for pattern in patterns:
                matches = re.finditer(pattern, clinical_text, re.IGNORECASE)
                for match in matches:
                    term_text = match.group(1) if match.lastindex else match.group(0)
                    term_text = term_text.strip()
                    
                    if len(term_text) > 2:  # Filter very short matches
                        # Get context (surrounding text)
                        start = max(0, match.start() - 50)
                        end = min(len(clinical_text), match.end() + 50)
                        context = clinical_text[start:end]
                        
                        extracted_terms.append(MedicalTerm(
                            text=term_text,
                            category=category,
                            start_position=match.start(),
                            end_position=match.end(),
                            context=context
                        ))
        
        # Use LLM for additional extraction
        llm_terms = self._extract_terms_with_llm(clinical_text)
        extracted_terms.extend(llm_terms)
        
        # Remove duplicates
        unique_terms = self._deduplicate_terms(extracted_terms)
        
        logger.info(f"Extracted {len(unique_terms)} unique medical terms")
        
        return unique_terms
    
    def standardize_term(
        self,
        term: str,
        coding_system: CodingSystem
    ) -> List[StandardizedCode]:
        """
        Map a medical term to standard codes.
        
        Args:
            term: The medical term to standardize
            coding_system: Target coding system
            
        Returns:
            List of StandardizedCode objects
        """
        logger.info(f"Standardizing term '{term}' to {coding_system.value}")
        
        term_lower = term.lower().strip()
        codes = []
        
        if coding_system == CodingSystem.ICD10:
            # Check direct mapping
            if term_lower in self.ICD10_MAPPINGS:
                code, description, confidence = self.ICD10_MAPPINGS[term_lower]
                codes.append(StandardizedCode(
                    code=code,
                    description=description,
                    coding_system=coding_system,
                    confidence=confidence,
                    alternatives=[]
                ))
            else:
                # Try fuzzy matching or LLM-based mapping
                codes = self._map_with_llm(term, coding_system)
        
        elif coding_system == CodingSystem.SNOMED_CT:
            if term_lower in self.SNOMED_MAPPINGS:
                code, description, confidence = self.SNOMED_MAPPINGS[term_lower]
                codes.append(StandardizedCode(
                    code=code,
                    description=description,
                    coding_system=coding_system,
                    confidence=confidence,
                    alternatives=[]
                ))
            else:
                codes = self._map_with_llm(term, coding_system)
        
        # Add alternatives for ambiguous terms
        if codes and codes[0].confidence < 0.8:
            alternatives = self._find_alternatives(term, coding_system)
            codes[0].alternatives = alternatives
        
        return codes
    
    def validate_mapping(
        self,
        term: str,
        code: str,
        coding_system: CodingSystem
    ) -> float:
        """
        Validate the accuracy of a term-to-code mapping.
        
        Args:
            term: Medical term
            code: Assigned code
            coding_system: Coding system
            
        Returns:
            Confidence score between 0.0 and 1.0
        """
        term_lower = term.lower().strip()
        
        # Check against known mappings
        if coding_system == CodingSystem.ICD10:
            if term_lower in self.ICD10_MAPPINGS:
                expected_code, _, confidence = self.ICD10_MAPPINGS[term_lower]
                if code == expected_code:
                    return confidence
                else:
                    return 0.3  # Wrong code
        
        elif coding_system == CodingSystem.SNOMED_CT:
            if term_lower in self.SNOMED_MAPPINGS:
                expected_code, _, confidence = self.SNOMED_MAPPINGS[term_lower]
                if code == expected_code:
                    return confidence
                else:
                    return 0.3
        
        # Default: moderate confidence for unknown mappings
        return 0.6
    
    def _extract_terms_with_llm(self, clinical_text: str) -> List[MedicalTerm]:
        """Use LLM to extract additional medical terms."""
        prompt = f"""Extract medical terms from the following clinical text. Identify:
- Diagnoses
- Medications
- Procedures
- Vital signs
- Allergies

Clinical Text:
{clinical_text[:1000]}  

List each term with its category."""
        
        try:
            response = self.bedrock_client.invoke_model(
                prompt=prompt,
                max_tokens=500,
                temperature=0.1
            )
            
            # Parse response (simplified)
            terms = []
            lines = response.split('\n')
            for line in lines:
                if ':' in line:
                    parts = line.split(':', 1)
                    if len(parts) == 2:
                        category_str = parts[0].strip().lower()
                        term_text = parts[1].strip()
                        
                        # Map category string to enum
                        category = self._map_category_string(category_str)
                        if category:
                            terms.append(MedicalTerm(
                                text=term_text,
                                category=category,
                                start_position=0,
                                end_position=0,
                                context=""
                            ))
            
            return terms
        except Exception as e:
            logger.warning(f"LLM extraction failed: {str(e)}")
            return []
    
    def _map_with_llm(
        self,
        term: str,
        coding_system: CodingSystem
    ) -> List[StandardizedCode]:
        """Use LLM to map term to coding system."""
        prompt = f"""Map the medical term "{term}" to {coding_system.value} code.

Provide:
- Code
- Description
- Confidence (0-100)

Format: CODE | Description | Confidence"""
        
        try:
            response = self.bedrock_client.invoke_model(
                prompt=prompt,
                max_tokens=200,
                temperature=0.1
            )
            
            # Parse response
            if '|' in response:
                parts = response.split('|')
                if len(parts) >= 3:
                    code = parts[0].strip()
                    description = parts[1].strip()
                    confidence_str = parts[2].strip().rstrip('%')
                    confidence = float(confidence_str) / 100.0
                    
                    return [StandardizedCode(
                        code=code,
                        description=description,
                        coding_system=coding_system,
                        confidence=confidence,
                        alternatives=[]
                    )]
        except Exception as e:
            logger.warning(f"LLM mapping failed: {str(e)}")
        
        return []
    
    def _find_alternatives(
        self,
        term: str,
        coding_system: CodingSystem
    ) -> List[AlternativeCode]:
        """Find alternative codes for ambiguous terms."""
        # Simplified: return empty list
        # In production, query terminology database for similar terms
        return []
    
    def _deduplicate_terms(self, terms: List[MedicalTerm]) -> List[MedicalTerm]:
        """Remove duplicate terms."""
        seen = set()
        unique = []
        
        for term in terms:
            key = (term.text.lower(), term.category)
            if key not in seen:
                seen.add(key)
                unique.append(term)
        
        return unique
    
    def _map_category_string(self, category_str: str) -> TermCategory:
        """Map category string to TermCategory enum."""
        mapping = {
            "diagnosis": TermCategory.DIAGNOSIS,
            "medication": TermCategory.MEDICATION,
            "procedure": TermCategory.PROCEDURE,
            "vital sign": TermCategory.VITAL_SIGN,
            "allergy": TermCategory.ALLERGY,
        }
        return mapping.get(category_str)
