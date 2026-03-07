"""Patient Education Generator - Creates patient-friendly education materials."""

from datetime import datetime
from typing import Optional
import textstat
from config.logging_config import logger
from app.services.bedrock_client import BedrockClient
from app.models.data_models import (
    EducationMaterial,
    ReadabilityScore,
    PlainLanguageTranslation,
    ContentStructure
)


class PatientEducationGenerator:
    """Transforms clinical information into patient-friendly education materials."""
    
    SYSTEM_PROMPT = """You are a patient education specialist. Your role is to translate medical information into clear, simple language that patients can understand.

CRITICAL RULES:
1. Write at an 8th-grade reading level or below
2. Use plain language - avoid medical jargon
3. When medical terms are necessary, explain them simply
4. Use analogies and examples to explain complex concepts
5. Structure content with clear headings and bullet points
6. Include actionable next steps
7. Always include disclaimer about consulting healthcare providers

Output format:
- Title
- What is [condition]? (simple explanation)
- Key Points: (bullet list)
- What to do: (actionable steps)
- When to call your doctor: (warning signs)
- Disclaimer"""
    
    STANDARD_DISCLAIMER = "This information is for educational purposes only. Always consult your healthcare provider for medical advice, diagnosis, or treatment."
    
    def __init__(self):
        """Initialize the Patient Education Generator."""
        self.bedrock_client = BedrockClient()
        self.target_reading_level = 8.0
    
    def generate_material(
        self,
        clinical_info: str,
        topic: str,
        reading_level: int = 8
    ) -> EducationMaterial:
        """
        Generate patient education material from clinical information.
        
        Args:
            clinical_info: Source clinical information
            topic: Main topic or condition
            reading_level: Target reading grade level
            
        Returns:
            EducationMaterial with plain-language content
        """
        logger.info(f"Generating patient education material for topic: {topic}")
        
        # Build prompt
        prompt = self._build_education_prompt(clinical_info, topic, reading_level)
        
        # Generate content
        try:
            content = self.bedrock_client.invoke_with_retry(
                prompt=prompt,
                system_prompt=self.SYSTEM_PROMPT,
                max_tokens=2000,
                temperature=0.3
            )
        except Exception as e:
            logger.error(f"Education material generation failed: {str(e)}")
            raise
        
        # Add disclaimer if not present
        if self.STANDARD_DISCLAIMER not in content:
            content += f"\n\n**Important:** {self.STANDARD_DISCLAIMER}"
        
        # Assess readability
        readability = self.assess_readability(content)
        
        # Extract structure
        structure = self._extract_structure(content)
        
        # Extract disclaimers
        disclaimers = self._extract_disclaimers(content)
        
        result = EducationMaterial(
            content=content,
            reading_level=readability.grade_level,
            structure=structure,
            disclaimers=disclaimers,
            source_clinical_info=clinical_info[:200],  # Store truncated source
            generation_timestamp=datetime.utcnow()
        )
        
        logger.info(
            f"Education material generated: reading_level={readability.grade_level:.1f}, "
            f"length={len(content)} chars"
        )
        
        return result
    
    def assess_readability(
        self,
        text: str
    ) -> ReadabilityScore:
        """
        Assess the reading level of text.
        
        Args:
            text: Text to assess
            
        Returns:
            ReadabilityScore with grade level and metrics
        """
        # Calculate various readability metrics
        flesch_reading_ease = textstat.flesch_reading_ease(text)
        flesch_kincaid_grade = textstat.flesch_kincaid_grade(text)
        smog_index = textstat.smog_index(text)
        
        # Average grade level
        grade_level = (flesch_kincaid_grade + smog_index) / 2
        
        return ReadabilityScore(
            grade_level=grade_level,
            flesch_reading_ease=flesch_reading_ease,
            flesch_kincaid_grade=flesch_kincaid_grade,
            smog_index=smog_index
        )
    
    def translate_terminology(
        self,
        medical_term: str
    ) -> PlainLanguageTranslation:
        """
        Translate medical terminology to plain language.
        
        Args:
            medical_term: Medical term to translate
            
        Returns:
            PlainLanguageTranslation with simple explanation
        """
        logger.info(f"Translating medical term: {medical_term}")
        
        prompt = f"""Translate the medical term "{medical_term}" into plain language that an 8th grader can understand.

Provide:
1. Simple explanation (one sentence)
2. Analogy or example (if helpful)
3. More detailed explanation (2-3 sentences)

Use everyday words. Avoid medical jargon."""
        
        try:
            response = self.bedrock_client.invoke_model(
                prompt=prompt,
                max_tokens=300,
                temperature=0.3
            )
            
            # Parse response (simplified)
            lines = response.split('\n')
            plain_language = lines[0] if lines else response
            
            # Extract analogy if present
            analogy = None
            for line in lines:
                if 'analogy' in line.lower() or 'like' in line.lower():
                    analogy = line.strip()
                    break
            
            return PlainLanguageTranslation(
                original_term=medical_term,
                plain_language=plain_language,
                analogy=analogy,
                explanation=response
            )
        except Exception as e:
            logger.error(f"Term translation failed: {str(e)}")
            # Fallback
            return PlainLanguageTranslation(
                original_term=medical_term,
                plain_language=medical_term,
                explanation="Translation unavailable"
            )
    
    def _build_education_prompt(
        self,
        clinical_info: str,
        topic: str,
        reading_level: int
    ) -> str:
        """Build the education material generation prompt."""
        prompt = f"""Create patient education material about {topic} based on this clinical information:

{clinical_info}

Requirements:
- Write at a {reading_level}th-grade reading level
- Use simple, everyday language
- Explain medical terms in plain language
- Include analogies for complex concepts
- Structure with clear headings and bullet points
- Provide actionable next steps
- Include when to call the doctor
- Add appropriate disclaimer

Make it easy to understand and helpful for patients."""
        
        return prompt
    
    def _extract_structure(self, content: str) -> ContentStructure:
        """Extract structure elements from content."""
        import re
        
        # Extract headings (lines that end with : or are in title case)
        headings = []
        lines = content.split('\n')
        for line in lines:
            line = line.strip()
            if line.endswith(':') or (line.istitle() and len(line) < 100):
                headings.append(line)
        
        # Extract bullet points
        bullet_points = []
        for line in lines:
            line = line.strip()
            if line.startswith(('-', '•', '*', '·')):
                bullet_points.append(line.lstrip('-•*· '))
        
        # Extract next steps (look for action-oriented sentences)
        next_steps = []
        action_patterns = [
            r'(?:you should|you need to|make sure to|remember to)\s+(.+)',
            r'(?:call|contact|see|visit)\s+(?:your|a)\s+(?:doctor|healthcare provider|physician)',
        ]
        
        for pattern in action_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                step = match.group(0).strip()
                if step and len(step) < 200:
                    next_steps.append(step)
        
        return ContentStructure(
            headings=headings[:10],  # Limit to 10
            bullet_points=bullet_points[:20],  # Limit to 20
            next_steps=next_steps[:10]  # Limit to 10
        )
    
    def _extract_disclaimers(self, content: str) -> list[str]:
        """Extract disclaimer statements from content."""
        disclaimers = []
        
        # Look for disclaimer keywords
        disclaimer_keywords = [
            'disclaimer',
            'consult your healthcare provider',
            'consult your doctor',
            'seek medical advice',
            'for educational purposes only'
        ]
        
        lines = content.split('\n')
        for line in lines:
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in disclaimer_keywords):
                disclaimers.append(line.strip())
        
        # Always include standard disclaimer
        if self.STANDARD_DISCLAIMER not in disclaimers:
            disclaimers.append(self.STANDARD_DISCLAIMER)
        
        return disclaimers
