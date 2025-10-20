"""
LLM Client for OpenAI API integration.
Provides a simple wrapper for OpenAI's chat completions API.
"""

import os
import time
from typing import Optional
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class LLMClient:
    """
    Simple wrapper for OpenAI API with error handling and retries.
    """
    
    def __init__(self, model: str = "gpt-3.5-turbo", max_retries: int = 3):
        """
        Initialize the LLM client.
        
        Args:
            model: OpenAI model to use
            max_retries: Maximum number of retries for failed requests
        """
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = model
        self.max_retries = max_retries
    
    def chat(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Send a chat completion request to OpenAI.
        
        Args:
            prompt: User message
            system_prompt: Optional system message
            
        Returns:
            Generated response text
            
        Raises:
            Exception: If all retries fail
        """
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.append({"role": "user", "content": prompt})
        
        for attempt in range(self.max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=0.7,
                    max_tokens=2000
                )
                return response.choices[0].message.content
                
            except Exception as e:
                if attempt == self.max_retries - 1:
                    raise Exception(f"Failed to get LLM response after {self.max_retries} attempts: {str(e)}")
                
                # Wait before retry
                time.sleep(2 ** attempt)
        
        raise Exception("Unexpected error in LLM client")
    
    def is_available(self) -> bool:
        """
        Check if the LLM client is properly configured.
        
        Returns:
            True if API key is available, False otherwise
        """
        return os.getenv("OPENAI_API_KEY") is not None
