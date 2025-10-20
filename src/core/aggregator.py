"""
Aggregator component of ROMA architecture.
Combines results from multiple subtasks into a coherent final answer.
"""

from typing import List, Dict, Any
from ..tools.llm_client import LLMClient


class Aggregator:
    """
    Synthesizes results from multiple subtasks into a coherent response.
    """
    
    def __init__(self, llm_client: LLMClient):
        """
        Initialize the aggregator.
        
        Args:
            llm_client: LLM client for intelligent result synthesis
        """
        self.llm_client = llm_client
    
    def aggregate(self, results: List[str], original_query: str = "") -> str:
        """
        Combine multiple results into a coherent final answer.
        
        Args:
            results: List of results from subtasks
            original_query: Original user query for context
            
        Returns:
            Synthesized, coherent answer
            
        Raises:
            Exception: If aggregation fails
        """
        if not results:
            return "No results to aggregate."
        
        if len(results) == 1:
            return results[0]
        
        try:
            return self._llm_aggregate(results, original_query)
        except Exception as e:
            # Fallback to simple concatenation if LLM fails
            return self._fallback_aggregate(results)
    
    def _llm_aggregate(self, results: List[str], original_query: str) -> str:
        """
        Use LLM to intelligently synthesize multiple results.
        
        Args:
            results: List of results to synthesize
            original_query: Original query for context
            
        Returns:
            Synthesized response
        """
        system_prompt = """You are an expert at synthesizing information from multiple sources into a coherent, comprehensive response.

        Your task is to:
        1. Combine information from multiple sources
        2. Remove redundancy and contradictions
        3. Organize information logically
        4. Provide a well-structured, comprehensive answer
        5. Maintain accuracy and cite key points
        6. Ensure the response directly addresses the original question

        Structure your response with clear sections and logical flow."""
        
        # Format results for the prompt
        formatted_results = self._format_results_for_synthesis(results)
        
        prompt = f"""Original Query: "{original_query}"

        Here are the results from multiple research subtasks:

        {formatted_results}

        Please synthesize these results into a comprehensive, well-structured answer that directly addresses the original query. 
        Organize the information logically and ensure all key points are included without redundancy."""
        
        return self.llm_client.chat(prompt, system_prompt)
    
    def _format_results_for_synthesis(self, results: List[str]) -> str:
        """
        Format results for LLM synthesis.
        
        Args:
            results: List of result strings
            
        Returns:
            Formatted string for synthesis
        """
        formatted = []
        for i, result in enumerate(results, 1):
            formatted.append(f"Result {i}:")
            formatted.append(result)
            formatted.append("")  # Empty line for separation
        
        return "\n".join(formatted)
    
    def _fallback_aggregate(self, results: List[str]) -> str:
        """
        Fallback aggregation using simple concatenation.
        
        Args:
            results: List of results to combine
            
        Returns:
            Simple concatenated response
        """
        # Remove duplicates and empty results
        unique_results = []
        seen = set()
        
        for result in results:
            if result and result.strip() and result not in seen:
                unique_results.append(result)
                seen.add(result)
        
        if not unique_results:
            return "No valid results to aggregate."
        
        # Simple concatenation with separators
        return "\n\n---\n\n".join(unique_results)
    
    def aggregate_with_metadata(self, results_with_metadata: List[Dict[str, Any]], original_query: str = "") -> str:
        """
        Aggregate results that include metadata (priority, type, etc.).
        
        Args:
            results_with_metadata: List of dictionaries with 'result' and metadata
            original_query: Original query for context
            
        Returns:
            Synthesized response
        """
        if not results_with_metadata:
            return "No results to aggregate."
        
        # Sort by priority if available
        try:
            sorted_results = sorted(
                results_with_metadata, 
                key=lambda x: x.get('priority', 1)
            )
        except (TypeError, KeyError):
            sorted_results = results_with_metadata
        
        # Extract just the results for synthesis
        results = [item.get('result', '') for item in sorted_results if item.get('result')]
        
        return self.aggregate(results, original_query)
    
    def create_summary(self, results: List[str], max_length: int = 500) -> str:
        """
        Create a concise summary of aggregated results.
        
        Args:
            results: List of results to summarize
            max_length: Maximum length of summary
            
        Returns:
            Concise summary
        """
        if not results:
            return "No results to summarize."
        
        if len(results) == 1:
            result = results[0]
            return result[:max_length] + "..." if len(result) > max_length else result
        
        try:
            system_prompt = f"""Create a concise summary of the following information in no more than {max_length} characters.
            
            Focus on the most important points and key findings. Be clear and direct."""
            
            formatted_results = self._format_results_for_synthesis(results)
            prompt = f"Summarize the following information:\n\n{formatted_results}"
            
            summary = self.llm_client.chat(prompt, system_prompt)
            return summary[:max_length] if len(summary) > max_length else summary
            
        except Exception:
            # Fallback to truncating the first result
            return results[0][:max_length] + "..." if len(results[0]) > max_length else results[0]
