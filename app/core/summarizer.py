"""Clinical Note Summarizer - Generates concise summaries of clinical notes."""

import time
import re
from typing import List, Optional
from config.logging_config import logger
from config.settings import settings
from app.services.bedrock_client import BedrockClient
from app.models.data_models import (
    SummaryResult,
    FlaggedItem,
    ValidationResult
)


class ClinicalNoteSummarizer:
    """Generates concise, accurate summaries of clinical notes."""
    
    CRITICAL_SECTIONS = [
        "medications",
        "allergies",
        "vital signs",
        "diagnoses",
        "treatment plan",
        "chief complaint"
    ]
    
    SYSTEM_PROMPT = """You are a clinical documentation assistant. Your role is to summarize clinical notes accurately while preserving all critical medical information.

CRITICAL RULES:
1. Preserve ALL medications, allergies, vital signs, diagnoses, and treatment plans
2. Maintain temporal sequence of events
3. Flag any ambiguous or incomplete information
4. Do NOT add information not present in the source
5. Use clear, professional medical language

Output format:
- Summary (concise paragraph)
- Critical Information: (list medications, allergies, vital signs)
- Flagged Items: (list any ambiguous or incomplete sections)"""
    
    def __init__(self):
        """Initialize the Clinical Note Summarizer."""
        self.bedrock_client = BedrockClient()
        self.max_note_length = settings.max_note_length
    
    def summarize(
        self,
        clinical_note: str,
        max_length: int = 500,
        preserve_sections: Optional[List[str]] = None
    ) -> SummaryResult:
        """
        Generate a summary of a clinical note.
        
        Args:
            clinical_note: The full clinical note text
            max_length: Maximum length of summary in words
            preserve_sections: Sections that must be included
            
        Returns:
            SummaryResult containing summary text, confidence score, and flagged items
        """
        start_time = time.time()
        
        logger.info(f"Starting summarization of note ({len(clinical_note)} chars)")
        
        # Validate input length
        word_count = len(clinical_note.split())
        if word_count > self.max_note_length:
            logger.warning(f"Note exceeds max length: {word_count} > {self.max_note_length}")
        
        # Build prompt
        prompt = self._build_summarization_prompt(
            clinical_note,
            max_length,
            preserve_sections
        )
        
        # Generate summary
        try:
            response = self.bedrock_client.invoke_with_retry(
                prompt=prompt,
                system_prompt=self.SYSTEM_PROMPT,
                max_tokens=1500,
                temperature=0.2
            )
        except Exception as e:
            logger.error(f"Summarization failed: {str(e)}")
            raise
        
        # Parse response
        summary_text, flagged_items = self._parse_summary_response(response)
        
        # Validate completeness
        validation = self.validate_completeness(clinical_note, summary_text)
        
        # Check temporal sequence
        temporal_maintained = self._check_temporal_sequence(clinical_note, summary_text)
        
        processing_time = time.time() - start_time
        
        result = SummaryResult(
            summary_text=summary_text,
            confidence_score=validation.completeness_score,
            flagged_items=flagged_items,
            critical_info_preserved=validation.is_valid,
            processing_time_seconds=processing_time,
            temporal_sequence_maintained=temporal_maintained
        )
        
        logger.info(
            f"Summarization complete: {processing_time:.2f}s, "
            f"confidence={validation.completeness_score:.2f}"
        )
        
        return result
    
    def validate_completeness(
        self,
        original: str,
        summary: str
    ) -> ValidationResult:
        """
        Validate that summary preserves critical information.
        
        Args:
            original: Original clinical note
            summary: Generated summary
            
        Returns:
            ValidationResult with missing critical items
        """
        missing_items = []
        issues = []
        
        original_lower = original.lower()
        summary_lower = summary.lower()
        
        # Check for critical sections
        for section in self.CRITICAL_SECTIONS:
            if section in original_lower and section not in summary_lower:
                # Check if content from that section is present
                section_content = self._extract_section_content(original, section)
                if section_content and not self._content_preserved(section_content, summary):
                    missing_items.append(section)
                    issues.append(f"Critical section '{section}' may be incomplete")
        
        # Extract specific critical items
        medications = self._extract_medications(original)
        summary_medications = self._extract_medications(summary)
        
        for med in medications:
            if med not in summary_medications:
                missing_items.append(f"Medication: {med}")
                issues.append(f"Medication '{med}' not found in summary")
        
        # Calculate completeness score
        if not missing_items:
            completeness_score = 1.0
        else:
            # Penalize based on number of missing items
            penalty = len(missing_items) * 0.15
            completeness_score = max(0.0, 1.0 - penalty)
        
        is_valid = completeness_score >= 0.7
        
        return ValidationResult(
            is_valid=is_valid,
            missing_items=missing_items,
            completeness_score=completeness_score,
            issues=issues
        )
    
    def _build_summarization_prompt(
        self,
        clinical_note: str,
        max_length: int,
        preserve_sections: Optional[List[str]]
    ) -> str:
        """Build the summarization prompt."""
        prompt = f"""Summarize the following clinical note in approximately {max_length} words.

Clinical Note:
{clinical_note}

Requirements:
- Preserve ALL critical medical information (medications, allergies, vital signs, diagnoses, treatment plans)
- Maintain temporal sequence of events
- Flag any ambiguous or incomplete information
- Do NOT add information not in the source
"""
        
        if preserve_sections:
            prompt += f"\nEnsure these sections are included: {', '.join(preserve_sections)}"
        
        prompt += "\n\nProvide your response in this format:\nSummary: [your summary]\nFlagged Items: [any concerns or ambiguities]"
        
        return prompt
    
    def _parse_summary_response(self, response: str) -> tuple[str, List[FlaggedItem]]:
        """Parse the LLM response into summary and flagged items."""
        flagged_items = []
        
        # Extract summary section
        summary_match = re.search(r'Summary:\s*(.+?)(?=Flagged Items:|$)', response, re.DOTALL | re.IGNORECASE)
        if summary_match:
            summary_text = summary_match.group(1).strip()
        else:
            # Fallback: use entire response
            summary_text = response.strip()
        
        # Extract flagged items
        flagged_match = re.search(r'Flagged Items:\s*(.+)', response, re.DOTALL | re.IGNORECASE)
        if flagged_match:
            flagged_text = flagged_match.group(1).strip()
            
            # Parse flagged items (simple line-based parsing)
            if flagged_text and flagged_text.lower() not in ['none', 'n/a', 'no issues']:
                lines = flagged_text.split('\n')
                for line in lines:
                    line = line.strip('- ').strip()
                    if line:
                        flagged_items.append(FlaggedItem(
                            section="general",
                            reason=line,
                            severity="medium"
                        ))
        
        return summary_text, flagged_items
    
    def _check_temporal_sequence(self, original: str, summary: str) -> bool:
        """Check if temporal sequence is maintained."""
        # Extract temporal markers
        temporal_patterns = [
            r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',  # Dates
            r'\b(?:morning|afternoon|evening|night)\b',
            r'\b(?:before|after|during|following)\b',
            r'\b(?:day \d+|week \d+|month \d+)\b'
        ]
        
        original_markers = []
        summary_markers = []
        
        for pattern in temporal_patterns:
            original_markers.extend(re.findall(pattern, original, re.IGNORECASE))
            summary_markers.extend(re.findall(pattern, summary, re.IGNORECASE))
        
        # If no temporal markers, assume maintained
        if not original_markers:
            return True
        
        # Check if summary has some temporal markers
        return len(summary_markers) > 0
    
    def _extract_section_content(self, text: str, section: str) -> str:
        """Extract content from a specific section."""
        pattern = rf'{section}[:\s]+(.+?)(?=\n[A-Z]|\Z)'
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        return match.group(1).strip() if match else ""
    
    def _content_preserved(self, original_content: str, summary: str) -> bool:
        """Check if content is preserved in summary."""
        # Extract key terms
        original_terms = set(re.findall(r'\b[a-z]{4,}\b', original_content.lower()))
        summary_terms = set(re.findall(r'\b[a-z]{4,}\b', summary.lower()))
        
        if not original_terms:
            return True
        
        # Check overlap
        overlap = len(original_terms & summary_terms)
        preservation_ratio = overlap / len(original_terms)
        
        return preservation_ratio >= 0.5
    
    def _extract_medications(self, text: str) -> List[str]:
        """Extract medication names from text."""
        medications = []
        
        # Common medication patterns
        patterns = [
            r'(?:medication|drug|prescription)[:\s]+([A-Za-z]+)',
            r'\b([A-Z][a-z]+(?:in|ol|ide|ate|one))\s+\d+\s*mg\b',
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                med = match.group(1).strip()
                if len(med) > 3:
                    medications.append(med)
        
        return list(set(medications))
