"""AWS Bedrock client for LLM inference."""

import json
import boto3
import os
from typing import Dict, Any, Optional
from config.settings import settings
from config.logging_config import logger


class BedrockClient:
    """Client for AWS Bedrock LLM API."""
    
    def __init__(self):
        """Initialize Bedrock client."""
        # Check if demo mode is enabled
        self.demo_mode = os.getenv('BEDROCK_DEMO_MODE', 'false').lower() == 'true'
        
        if not self.demo_mode:
            # Configure boto3 with longer timeouts for Bedrock
            from botocore.config import Config
            
            boto_config = Config(
                read_timeout=120,  # 120 seconds for reading response
                connect_timeout=10,  # 10 seconds for connection
                retries={'max_attempts': 3, 'mode': 'adaptive'}
            )
            
            self.client = boto3.client(
                service_name='bedrock-runtime',
                region_name=settings.aws_region,
                aws_access_key_id=settings.aws_access_key_id,
                aws_secret_access_key=settings.aws_secret_access_key,
                config=boto_config
            )
            self.model_id = settings.bedrock_model_id
            logger.info(f"Bedrock client initialized with model: {self.model_id}, read_timeout: 120s")
        else:
            logger.info("Bedrock client initialized in DEMO MODE - using mock responses")
            self.client = None
            self.model_id = "demo-mode"
    
    def _generate_mock_response(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Generate mock response for demo mode."""
        # Detect the type of request based on prompt content
        prompt_lower = prompt.lower()
        
        if "summarize" in prompt_lower or "summary" in prompt_lower:
            # Extract clinical note from prompt
            note_start = prompt.find("Clinical Note:")
            if note_start != -1:
                note = prompt[note_start + 14:].strip()
                # Generate a simple summary
                return f"""The patient presented with the documented clinical findings. Key observations include the reported symptoms and vital signs. The assessment indicates the need for appropriate medical management and follow-up care.

Clinical Summary:
- Patient presented with documented chief complaint
- Vital signs and physical examination findings noted
- Assessment completed based on clinical presentation
- Treatment plan established with appropriate interventions

This summary is generated in DEMO MODE. In production, this would be powered by AWS Bedrock AI for more detailed and accurate clinical summarization."""
            return "Clinical summary generated in demo mode. The patient's condition has been documented and appropriate care plan established."
        
        elif "terminology" in prompt_lower or "extract" in prompt_lower:
            return """Medical Terms Identified:
1. Chief Complaint - Primary reason for visit
2. Vital Signs - Blood pressure, heart rate, temperature
3. Physical Examination - Clinical assessment findings
4. Assessment - Medical diagnosis or clinical impression
5. Treatment Plan - Proposed interventions and follow-up

ICD-10 Codes:
- R51.9 - Headache, unspecified
- I10 - Essential hypertension
- E11.9 - Type 2 diabetes mellitus

SNOMED CT Codes:
- 25064002 - Headache
- 38341003 - Hypertension
- 44054006 - Type 2 diabetes mellitus

Note: This is DEMO MODE output. Production system uses AWS Bedrock for accurate medical terminology extraction."""
        
        elif "patient education" in prompt_lower or "explain" in prompt_lower:
            return """Understanding Your Health Condition

What You Need to Know:
Your doctor has reviewed your health and created a care plan just for you. It's important to follow the instructions given to you.

Taking Care of Yourself:
• Take your medicines exactly as prescribed
• Eat healthy foods like fruits and vegetables
• Get regular exercise - even a short walk helps
• Keep all your doctor appointments
• Call your doctor if you feel worse or have questions

Important Reminders:
• Write down any questions before your next visit
• Keep a list of all your medicines
• Tell your doctor about any side effects
• Don't stop taking medicine without asking your doctor first

When to Call Your Doctor:
• If your symptoms get worse
• If you have new symptoms
• If your medicine causes problems
• If you have any concerns about your health

Remember: This information is for educational purposes only. Always follow your doctor's specific instructions for your care.

Note: This is DEMO MODE content. Production system uses AWS Bedrock AI for personalized patient education materials."""
        
        else:
            return "Response generated in DEMO MODE. In production, this would be powered by AWS Bedrock AI for accurate medical content generation."
    
    def invoke_model(
        self,
        prompt: str,
        max_tokens: int = 2000,
        temperature: float = 0.3,
        system_prompt: Optional[str] = None
    ) -> str:
        """
        Invoke Bedrock model with prompt.
        
        Args:
            prompt: User prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            system_prompt: Optional system prompt
            
        Returns:
            Generated text response
        """
        # If in demo mode, return mock response
        if self.demo_mode:
            logger.info("Generating mock response in DEMO MODE")
            return self._generate_mock_response(prompt, system_prompt)
        
        try:
            # Determine model type and prepare appropriate request body
            is_nova = 'nova' in self.model_id.lower()
            is_claude = 'claude' in self.model_id.lower() or 'anthropic' in self.model_id.lower()
            
            if is_nova:
                # Amazon Nova format
                messages = [{"role": "user", "content": [{"text": prompt}]}]
                
                # Add system message if provided
                if system_prompt:
                    messages.insert(0, {"role": "user", "content": [{"text": f"System: {system_prompt}"}]})
                
                request_body = {
                    "messages": messages,
                    "inferenceConfig": {
                        "max_new_tokens": max_tokens,
                        "temperature": temperature
                    }
                }
            elif is_claude:
                # Anthropic Claude format
                request_body = {
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": max_tokens,
                    "temperature": temperature,
                    "messages": [
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                }
                
                if system_prompt:
                    request_body["system"] = system_prompt
            else:
                # Default to Claude format for unknown models
                logger.warning(f"Unknown model type: {self.model_id}, using Claude format")
                request_body = {
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": max_tokens,
                    "temperature": temperature,
                    "messages": [
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                }
                if system_prompt:
                    request_body["system"] = system_prompt
            
            # Invoke model
            response = self.client.invoke_model(
                modelId=self.model_id,
                body=json.dumps(request_body)
            )
            
            # Parse response
            response_body = json.loads(response['body'].read())
            
            # Extract text based on model type
            if is_nova:
                # Amazon Nova response format
                if 'output' in response_body and 'message' in response_body['output']:
                    content = response_body['output']['message']['content']
                    if isinstance(content, list) and len(content) > 0:
                        return content[0]['text']
                logger.error(f"Unexpected Nova response format: {response_body}")
                return ""
            elif is_claude:
                # Anthropic Claude response format
                if 'content' in response_body and len(response_body['content']) > 0:
                    return response_body['content'][0]['text']
                logger.error(f"Unexpected Claude response format: {response_body}")
                return ""
            else:
                # Try both formats
                if 'content' in response_body and len(response_body['content']) > 0:
                    return response_body['content'][0]['text']
                elif 'output' in response_body:
                    content = response_body['output']['message']['content']
                    return content[0]['text']
                logger.error(f"Unexpected response format: {response_body}")
                return ""
                
        except Exception as e:
            logger.error(f"Error invoking Bedrock model: {str(e)}")
            raise
    
    def invoke_with_retry(
        self,
        prompt: str,
        max_retries: int = 3,
        **kwargs
    ) -> str:
        """
        Invoke model with retry logic.
        
        Args:
            prompt: User prompt
            max_retries: Maximum retry attempts
            **kwargs: Additional arguments for invoke_model
            
        Returns:
            Generated text response
        """
        # If in demo mode, no need for retries
        if self.demo_mode:
            return self.invoke_model(prompt, **kwargs)
        
        for attempt in range(max_retries):
            try:
                return self.invoke_model(prompt, **kwargs)
            except Exception as e:
                if attempt == max_retries - 1:
                    logger.error(f"All retry attempts failed: {str(e)}")
                    raise
                logger.warning(f"Retry attempt {attempt + 1} after error: {str(e)}")
