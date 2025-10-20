"""
Executor component of ROMA architecture.
Executes atomic tasks using available tools (web search, LLM queries).
"""

from typing import Dict, Any
from ..tools.llm_client import LLMClient
from ..tools.web_search import WebSearch


class Executor:
    """
    Executes atomic tasks using appropriate tools.
    """
    
    def __init__(self, llm_client: LLMClient, web_search: WebSearch):
        """
        Initialize the executor.
        
        Args:
            llm_client: LLM client for direct queries
            web_search: Web search client for research tasks
        """
        self.llm_client = llm_client
        self.web_search = web_search
    
    def execute(self, task: str) -> str:
        """
        Execute an atomic task using the most appropriate tool.
        
        Args:
            task: The atomic task to execute
            
        Returns:
            Result of task execution
            
        Raises:
            Exception: If task execution fails
        """
        # Determine the best tool for the task
        tool_type = self._select_tool(task)
        
        try:
            if tool_type == "search":
                return self._execute_search(task)
            elif tool_type == "llm":
                return self._execute_llm_query(task)
            else:
                # Default to search for research tasks
                return self._execute_search(task)
                
        except Exception as e:
            # Fallback to LLM if search fails
            try:
                return self._execute_llm_query(task)
            except Exception as fallback_error:
                raise Exception(f"Task execution failed: {str(e)}. Fallback also failed: {str(fallback_error)}")
    
    def _select_tool(self, task: str) -> str:
        """
        Select the most appropriate tool for the task.
        
        Args:
            task: Task to analyze
            
        Returns:
            Tool type: "search" or "llm"
        """
        # Keywords that suggest web search is needed
        search_keywords = [
            "search", "find", "latest", "current", "recent", "news", 
            "information about", "details about", "facts about"
        ]
        
        task_lower = task.lower()
        
        # If task contains search keywords, use web search
        if any(keyword in task_lower for keyword in search_keywords):
            return "search"
        
        # For general questions, prefer search for factual information
        if "?" in task and any(word in task_lower for word in ["what", "who", "when", "where", "how", "why"]):
            return "search"
        
        # Default to LLM for other cases
        return "llm"
    
    def _execute_search(self, task: str) -> str:
        """
        Execute task using web search.
        
        Args:
            task: Task to execute
            
        Returns:
            Search results formatted as text
        """
        # Extract search query from task
        query = self._extract_search_query(task)
        
        # Perform search
        results = self.web_search.search(query, num_results=5)
        
        if not results:
            return f"No search results found for: {query}"
        
        # Format results
        formatted_results = self.web_search.format_results(results)
        
        # Use LLM to synthesize search results into a coherent answer
        synthesis_prompt = f"""
        Based on the following search results, provide a comprehensive answer to the original question: "{task}"
        
        Search Results:
        {formatted_results}
        
        Please synthesize the information into a clear, well-structured response.
        """
        
        try:
            synthesized_answer = self.llm_client.chat(synthesis_prompt)
            return synthesized_answer
        except Exception:
            # If LLM synthesis fails, return raw search results
            return formatted_results
    
    def _execute_llm_query(self, task: str) -> str:
        """
        Execute task using direct LLM query.
        
        Args:
            task: Task to execute
            
        Returns:
            LLM response
        """
        system_prompt = """You are a helpful research assistant. Provide accurate, well-structured answers based on your knowledge. 
        If you're unsure about recent information, mention that the information might be outdated and suggest checking current sources."""
        
        return self.llm_client.chat(task, system_prompt)
    
    def _extract_search_query(self, task: str) -> str:
        """
        Extract a clean search query from a task.
        
        Args:
            task: Original task
            
        Returns:
            Clean search query
        """
        # Remove common prefixes
        prefixes_to_remove = [
            "search for ",
            "find ",
            "look up ",
            "research ",
            "what is ",
            "who is ",
            "when did ",
            "where is ",
            "how does ",
            "why does "
        ]
        
        query = task.lower().strip()
        
        for prefix in prefixes_to_remove:
            if query.startswith(prefix):
                query = query[len(prefix):]
                break
        
        # Remove question marks and clean up
        query = query.replace("?", "").strip()
        
        return query if query else task
