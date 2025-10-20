"""
Atomizer component of ROMA architecture.
Determines whether a task is atomic (can be executed directly) or needs decomposition.
"""

import re
from typing import List
from ..tools.llm_client import LLMClient


class Atomizer:
    """
    Determines if a task is atomic or needs to be broken down into subtasks.
    """
    
    def __init__(self, llm_client: LLMClient):
        """
        Initialize the atomizer.
        
        Args:
            llm_client: LLM client for intelligent task classification
        """
        self.llm_client = llm_client
    
    def is_atomic(self, task: str) -> bool:
        """
        Determine if a task is atomic (can be executed directly) or complex.
        
        Args:
            task: The task/query to analyze
            
        Returns:
            True if task is atomic, False if it needs decomposition
        """
        # Simple heuristic checks first
        if self._is_simple_search(task):
            return True
        
        if self._is_complex_query(task):
            return False
        
        # Use LLM for ambiguous cases
        return self._llm_classify_task(task)
    
    def _is_simple_search(self, task: str) -> bool:
        """
        Check if task is a simple search query.
        
        Args:
            task: Task to analyze
            
        Returns:
            True if it's a simple search
        """
        simple_patterns = [
            r"^search for .+$",
            r"^find .+$",
            r"^what is .+\?$",
            r"^who is .+\?$",
            r"^when did .+\?$",
            r"^where is .+\?$",
            r"^how does .+ work\?$"
        ]
        
        task_lower = task.lower().strip()
        return any(re.match(pattern, task_lower) for pattern in simple_patterns)
    
    def _is_complex_query(self, task: str) -> bool:
        """
        Check if task is clearly complex and needs decomposition.
        
        Args:
            task: Task to analyze
            
        Returns:
            True if it's clearly complex
        """
        complex_indicators = [
            "compare",
            "analyze",
            "research",
            "evaluate",
            "assess",
            "investigate",
            "comprehensive",
            "detailed analysis",
            "pros and cons",
            "advantages and disadvantages",
            "similarities and differences"
        ]
        
        task_lower = task.lower()
        return any(indicator in task_lower for indicator in complex_indicators)
    
    def _llm_classify_task(self, task: str) -> bool:
        """
        Use LLM to classify whether a task is atomic or complex.
        
        Args:
            task: Task to classify
            
        Returns:
            True if atomic, False if complex
        """
        system_prompt = """You are a task classifier for a research agent. 
        Determine if a task is atomic (can be executed with a single search/query) or complex (needs to be broken down into multiple subtasks).

        Atomic tasks are:
        - Simple questions that can be answered with one search
        - Single-concept queries
        - Direct information requests

        Complex tasks are:
        - Multi-part questions
        - Comparison requests
        - Analysis tasks requiring multiple perspectives
        - Research tasks with multiple aspects

        Respond with only "ATOMIC" or "COMPLEX"."""
        
        try:
            response = self.llm_client.chat(
                prompt=f"Task: {task}",
                system_prompt=system_prompt
            )
            
            return "ATOMIC" in response.upper()
            
        except Exception:
            # Fallback to heuristic if LLM fails
            return len(task.split()) < 10 and "?" in task
