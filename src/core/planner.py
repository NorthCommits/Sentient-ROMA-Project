"""
Planner component of ROMA architecture.
Breaks down complex tasks into smaller, manageable subtasks.
"""

from typing import List, Dict, Any
from ..tools.llm_client import LLMClient


class Planner:
    """
    Breaks down complex tasks into subtasks using LLM intelligence.
    """
    
    def __init__(self, llm_client: LLMClient):
        """
        Initialize the planner.
        
        Args:
            llm_client: LLM client for intelligent task decomposition
        """
        self.llm_client = llm_client
    
    def plan(self, task: str) -> List[Dict[str, Any]]:
        """
        Break down a complex task into subtasks.
        
        Args:
            task: The complex task to decompose
            
        Returns:
            List of subtask dictionaries with task descriptions and metadata
            
        Raises:
            Exception: If planning fails
        """
        try:
            # Use LLM to generate subtasks
            subtasks = self._llm_plan_task(task)
            
            # Validate and clean up subtasks
            validated_subtasks = self._validate_subtasks(subtasks, task)
            
            return validated_subtasks
            
        except Exception as e:
            # Fallback to simple heuristic decomposition
            return self._fallback_plan(task)
    
    def _llm_plan_task(self, task: str) -> List[Dict[str, Any]]:
        """
        Use LLM to intelligently decompose a task.
        
        Args:
            task: Task to decompose
            
        Returns:
            List of subtask dictionaries
        """
        system_prompt = """You are a task decomposition expert. Break down complex research tasks into 3-5 smaller, specific subtasks that can be executed independently.

        Each subtask should be:
        - Specific and actionable
        - Focused on a single aspect of the original task
        - Clear and unambiguous
        - Executable with a single search or query

        Return your response as a JSON list of objects, where each object has:
        - "task": The subtask description
        - "type": Either "search" or "analysis"
        - "priority": Integer from 1-5 (1 = highest priority)

        Example format:
        [
            {"task": "Search for recent developments in AI agents", "type": "search", "priority": 1},
            {"task": "Find information about AI agent applications", "type": "search", "priority": 2}
        ]"""
        
        prompt = f"""Decompose this complex task into subtasks: "{task}"

        Focus on creating specific, actionable subtasks that together will provide a comprehensive answer to the original question."""
        
        response = self.llm_client.chat(prompt, system_prompt)
        
        # Parse JSON response
        import json
        try:
            subtasks = json.loads(response)
            return subtasks if isinstance(subtasks, list) else []
        except json.JSONDecodeError:
            # If JSON parsing fails, try to extract tasks from text
            return self._extract_tasks_from_text(response)
    
    def _extract_tasks_from_text(self, text: str) -> List[Dict[str, Any]]:
        """
        Extract subtasks from LLM text response when JSON parsing fails.
        
        Args:
            text: LLM response text
            
        Returns:
            List of subtask dictionaries
        """
        lines = text.strip().split('\n')
        subtasks = []
        
        for i, line in enumerate(lines):
            line = line.strip()
            if line and not line.startswith('#') and not line.startswith('*'):
                # Clean up the line
                task = line.lstrip('0123456789.- ').strip()
                if task:
                    subtasks.append({
                        "task": task,
                        "type": "search",
                        "priority": i + 1
                    })
        
        return subtasks[:5]  # Limit to 5 subtasks
    
    def _validate_subtasks(self, subtasks: List[Dict[str, Any]], original_task: str) -> List[Dict[str, Any]]:
        """
        Validate and clean up generated subtasks.
        
        Args:
            subtasks: List of subtask dictionaries
            original_task: Original task for context
            
        Returns:
            Validated and cleaned subtasks
        """
        if not subtasks:
            return self._fallback_plan(original_task)
        
        validated = []
        for subtask in subtasks[:5]:  # Limit to 5 subtasks
            if isinstance(subtask, dict) and "task" in subtask:
                validated.append({
                    "task": str(subtask["task"]).strip(),
                    "type": subtask.get("type", "search"),
                    "priority": subtask.get("priority", 1)
                })
        
        # Ensure we have at least one subtask
        if not validated:
            return self._fallback_plan(original_task)
        
        return validated
    
    def _fallback_plan(self, task: str) -> List[Dict[str, Any]]:
        """
        Fallback planning using simple heuristics.
        
        Args:
            task: Task to decompose
            
        Returns:
            List of basic subtasks
        """
        task_lower = task.lower()
        
        # Common decomposition patterns
        if "compare" in task_lower:
            return [
                {"task": f"Research first option in: {task}", "type": "search", "priority": 1},
                {"task": f"Research second option in: {task}", "type": "search", "priority": 2},
                {"task": f"Compare and analyze differences in: {task}", "type": "analysis", "priority": 3}
            ]
        
        elif "research" in task_lower or "analyze" in task_lower:
            return [
                {"task": f"Find basic information about: {task}", "type": "search", "priority": 1},
                {"task": f"Find recent developments in: {task}", "type": "search", "priority": 2},
                {"task": f"Find expert opinions on: {task}", "type": "search", "priority": 3}
            ]
        
        else:
            # Generic decomposition
            return [
                {"task": f"Search for information about: {task}", "type": "search", "priority": 1},
                {"task": f"Find additional details about: {task}", "type": "search", "priority": 2}
            ]
