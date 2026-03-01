"""AWS Bedrock client for LLM inference."""

import json
import boto3
from typing import Dict, Any, Optional
from config.settings import settings
from config.logging_config import logger


class BedrockClient:
    """Client for AWS Bedrock LLM API."""
    
    def __init__(self):
        """Initialize Bedrock client."""
        self.client = boto3.client(
            service_name='bedrock-runtime',
            region_name=settings.aws_region,
            aws_access_key_id=settings.aws_access_key_id,
            aws_secret_access_key=settings.aws_secret_access_key
        )
        self.model_id = settings.bedrock_model_id
    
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
        try:
            # Prepare request body for Claude model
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
            
            # Extract text from response
            if 'content' in response_body and len(response_body['content']) > 0:
                return response_body['content'][0]['text']
            else:
                logger.error("Unexpected response format from Bedrock")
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
        for attempt in range(max_retries):
            try:
                return self.invoke_model(prompt, **kwargs)
            except Exception as e:
                if attempt == max_retries - 1:
                    logger.error(f"All retry attempts failed: {str(e)}")
                    raise
                logger.warning(f"Retry attempt {attempt + 1} after error: {str(e)}")
