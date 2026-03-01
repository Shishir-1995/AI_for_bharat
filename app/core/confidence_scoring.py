"""Confidence Scoring Module - Evaluates reliability of system outputs."""

import re
from typing import List, Dict
from difflib import SequenceMatcher
from config.logging_config import logger
from app.models.data_models import (
    ConfidenceScore,
    HallucinationFlag,
    ScopeAssessment,
    TaskType
)


class ConfidenceScoringModule:
    """Evaluates reliability of system outputs and flags uncertain results."""
    
    # Keywords indicating out-of-scope scenarios
    OUT_OF_SCOPE_KEYWORDS = [
        "experimental treatment",
        "investigational drug",
        "clinical trial",
        "rare disease",
        "orphan drug",
        "off-label use",
        "compassionate use"
    ]
    
    # Medical terms that should be present in source
    CRITICAL_MEDICAL_TERMS = [
        "diagnosis", "medication", "allergy", "vital signs",
        "treatment", "procedure", "symptom", "condition"
    ]
    
    def __init__(self):
        """Initialize the Confidence Scoring Module."""
        self.confidence_threshold = 0.7
    
    def score_output(
        self,
        input_text: str,
        output_text: str,
        task_type: TaskType
    ) -> ConfidenceScore:
        """
        Calculate confidence score for system output.
        
        Args:
            input_text: Original input
            output_text: Generated output
            task_type: Type of task
            
        Returns:
            ConfidenceScore with overall score and component scores
        """
        logger.info(f"Calculating confidence score for task type: {task_type.value}")
        
        component_scores = {}
        
        # Factual consistency check
        hallucination_flags = self.detect_hallucinations(input_text, output_text)
        consistency_score = 1.0 - (len(hallucination_flags) * 0.2)
        consistency_score = max(0.0, consistency_score)
        component_scores["factual_consistency"] = consistency_score
        
        # Content coverage check
        coverage_score = self._calculate_coverage(input_text, output_text)
        component_scores["content_coverage"] = coverage_score
        
        # Length appropriateness
        length_score = self._calculate_length_score(input_text, output_text, task_type)
        component_scores["length_appropriateness"] = length_score
        
        # Medical terminology preservation
        terminology_score = self._calculate_terminology_score(input_text, output_text)
        component_scores["terminology_preservation"] = terminology_score
        
        # Calculate overall score (weighted average)
        weights = {
            "factual_consistency": 0.4,
            "content_coverage": 0.3,
            "length_appropriateness": 0.1,
            "terminology_preservation": 0.2
        }
        
        overall_score = sum(
            component_scores[key] * weights[key]
            for key in weights
        )
        
        # Identify low confidence sections
        low_confidence_sections = []
        if consistency_score < self.confidence_threshold:
            low_confidence_sections.append("Factual consistency concerns detected")
        if coverage_score < self.confidence_threshold:
            low_confidence_sections.append("Incomplete content coverage")
        if terminology_score < self.confidence_threshold:
            low_confidence_sections.append("Medical terminology may be incomplete")
        
        requires_review = overall_score < self.confidence_threshold or len(hallucination_flags) > 0
        
        result = ConfidenceScore(
            overall_score=overall_score,
            component_scores=component_scores,
            requires_review=requires_review,
            low_confidence_sections=low_confidence_sections,
            hallucination_flags=hallucination_flags
        )
        
        logger.info(
            f"Confidence scoring complete: overall={overall_score:.2f}, "
            f"requires_review={requires_review}"
        )
        
        return result
    
    def detect_hallucinations(
        self,
        source: str,
        generated: str
    ) -> List[HallucinationFlag]:
        """
        Detect potential hallucinated information in generated text.
        
        Args:
            source: Source document
            generated: Generated text
            
        Returns:
            List of HallucinationFlag objects
        """
        flags = []
        
        # Extract medical facts from generated text
        generated_facts = self._extract_medical_facts(generated)
        source_lower = source.lower()
        
        for fact in generated_facts:
            # Check if fact is supported by source
            fact_lower = fact.lower()
            
            # Simple substring check
            if fact_lower not in source_lower:
                # Check for semantic similarity
                similarity = self._calculate_similarity(fact, source)
                
                if similarity < 0.3:  # Low similarity threshold
                    flags.append(HallucinationFlag(
                        content=fact,
                        reason="Fact not found in source document",
                        confidence=0.8,
                        position=generated.find(fact)
                    ))
        
        # Check for added diagnoses
        generated_diagnoses = self._extract_diagnoses(generated)
        source_diagnoses = self._extract_diagnoses(source)
        
        for diagnosis in generated_diagnoses:
            if diagnosis not in source_diagnoses:
                flags.append(HallucinationFlag(
                    content=diagnosis,
                    reason="Diagnosis not present in source",
                    confidence=0.9,
                    position=generated.find(diagnosis)
                ))
        
        return flags
    
    def assess_scope(
        self,
        clinical_scenario: str
    ) -> ScopeAssessment:
        """
        Assess whether scenario is within system's training scope.
        
        Args:
            clinical_scenario: Clinical scenario text
            
        Returns:
            ScopeAssessment with in-scope determination
        """
        scenario_lower = clinical_scenario.lower()
        
        # Check for out-of-scope keywords
        out_of_scope_matches = []
        for keyword in self.OUT_OF_SCOPE_KEYWORDS:
            if keyword in scenario_lower:
                out_of_scope_matches.append(keyword)
        
        if out_of_scope_matches:
            return ScopeAssessment(
                in_scope=False,
                confidence=0.8,
                reason=f"Scenario contains out-of-scope elements: {', '.join(out_of_scope_matches)}",
                recommendation="Manual review recommended for specialized scenarios"
            )
        
        # Check for very rare conditions (heuristic)
        if "rare" in scenario_lower or "uncommon" in scenario_lower:
            return ScopeAssessment(
                in_scope=True,
                confidence=0.5,
                reason="Scenario may involve rare conditions",
                recommendation="Verify accuracy with specialist"
            )
        
        # Default: in scope
        return ScopeAssessment(
            in_scope=True,
            confidence=0.9,
            reason="Scenario appears to be within standard clinical scope",
            recommendation="Standard review process"
        )
    
    def _extract_medical_facts(self, text: str) -> List[str]:
        """Extract medical facts from text."""
        facts = []
        
        # Extract sentences with medical keywords
        sentences = re.split(r'[.!?]+', text)
        
        for sentence in sentences:
            sentence = sentence.strip()
            if any(term in sentence.lower() for term in self.CRITICAL_MEDICAL_TERMS):
                if len(sentence) > 10:  # Avoid very short fragments
                    facts.append(sentence)
        
        return facts
    
    def _extract_diagnoses(self, text: str) -> List[str]:
        """Extract diagnosis mentions from text."""
        diagnoses = []
        
        # Pattern for common diagnosis formats
        patterns = [
            r'(?:diagnosis|diagnosed with|condition)[:\s]+([A-Za-z\s]+)',
            r'(?:has|presents with)\s+([a-z\s]+(?:disease|syndrome|disorder|condition))',
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                diagnosis = match.group(1).strip()
                if len(diagnosis) > 3:
                    diagnoses.append(diagnosis)
        
        return diagnoses
    
    def _calculate_coverage(self, source: str, output: str) -> float:
        """Calculate how well output covers source content."""
        # Extract key terms from source
        source_terms = set(re.findall(r'\b[a-z]{4,}\b', source.lower()))
        output_terms = set(re.findall(r'\b[a-z]{4,}\b', output.lower()))
        
        if not source_terms:
            return 1.0
        
        # Calculate overlap
        overlap = len(source_terms & output_terms)
        coverage = overlap / len(source_terms)
        
        return min(1.0, coverage * 1.5)  # Scale up slightly
    
    def _calculate_length_score(
        self,
        source: str,
        output: str,
        task_type: TaskType
    ) -> float:
        """Calculate appropriateness of output length."""
        source_len = len(source.split())
        output_len = len(output.split())
        
        if task_type == TaskType.SUMMARIZATION:
            # Summary should be 20-40% of original
            ideal_ratio = 0.3
            actual_ratio = output_len / max(source_len, 1)
            
            # Score based on how close to ideal
            deviation = abs(actual_ratio - ideal_ratio)
            score = max(0.0, 1.0 - (deviation * 2))
            
        elif task_type == TaskType.EDUCATION:
            # Education material can be longer
            if output_len >= 50:  # Minimum length
                score = 1.0
            else:
                score = output_len / 50
        else:
            # Default: any reasonable length
            score = 1.0 if output_len > 10 else 0.5
        
        return score
    
    def _calculate_terminology_score(self, source: str, output: str) -> float:
        """Calculate preservation of medical terminology."""
        # Extract capitalized medical terms
        source_terms = set(re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', source))
        output_terms = set(re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', output))
        
        if not source_terms:
            return 1.0
        
        preserved = len(source_terms & output_terms)
        score = preserved / len(source_terms)
        
        return score
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity between two texts."""
        return SequenceMatcher(None, text1.lower(), text2.lower()).ratio()
