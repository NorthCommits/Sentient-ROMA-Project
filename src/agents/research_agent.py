from typing import List
import os
import time
from dotenv import load_dotenv

from ..tools.llm_client import LLMClient
from ..tools.web_search import WebSearch
from ..core.atomizer import Atomizer
from ..core.planner import Planner
from ..core.executor import Executor
from ..core.aggregator import Aggregator
from ..utils.logger import get_logger

# Load environment variables
load_dotenv()


class ResearchAgent:
    """
    ResearchAgent implements the ROMA recursive plan-execute-aggregate loop.

    The agent recursively decides whether a task is atomic. If atomic, it executes it; otherwise,
    it plans subtasks, recursively solves them, and aggregates the results.
    """

    def __init__(self, max_depth: int | None = None):
        self.logger = get_logger(self.__class__.__name__)

        # Configure depth
        env_depth = os.getenv("MAX_RECURSION_DEPTH")
        self.max_depth = max_depth if max_depth is not None else int(env_depth) if env_depth else 3

        # Initialize tools and components
        llm = LLMClient()
        search = WebSearch()
        self.atomizer = Atomizer(llm)
        self.planner = Planner(llm)
        self.executor = Executor(llm, search)
        self.aggregator = Aggregator(llm)

    def run(self, query: str) -> str:
        start_time = time.time()
        self.logger.info(f"Starting research for query: {query}")
        try:
            answer = self._solve(query, depth=0)
        except Exception as e:
            self.logger.exception("Agent encountered an error")
            answer = f"An error occurred while processing the query: {str(e)}"
        elapsed = time.time() - start_time
        self.logger.info(f"Completed in {elapsed:.2f}s")
        return answer

    def _solve(self, task: str, depth: int) -> str:
        indent = "  " * depth
        self.logger.debug(f"{indent}Solve(depth={depth}): {task}")

        if depth >= self.max_depth:
            self.logger.warning(f"{indent}Max recursion depth reached; executing directly")
            return self.executor.execute(task)

        try:
            if self.atomizer.is_atomic(task):
                self.logger.info(f"{indent}Atomic -> execute")
                return self.executor.execute(task)
            else:
                self.logger.info(f"{indent}Complex -> plan subtasks")
                subtasks = self.planner.plan(task)
                if not subtasks:
                    self.logger.warning(f"{indent}Planner returned no subtasks; executing directly")
                    return self.executor.execute(task)

                # Sequential execution for clarity; could be parallelized later
                results: List[str] = []
                for i, sub in enumerate(sorted(subtasks, key=lambda x: x.get("priority", 1)), start=1):
                    subtask = sub.get("task", "").strip()
                    if not subtask:
                        continue
                    self.logger.info(f"{indent}→ Subtask {i}: {subtask}")
                    try:
                        sub_result = self._solve(subtask, depth=depth + 1)
                    except Exception:
                        self.logger.exception(f"{indent}Subtask failed; continuing")
                        sub_result = ""
                    results.append(sub_result)

                self.logger.info(f"{indent}Aggregate {len(results)} results")
                return self.aggregator.aggregate(results, original_query=task)
        except Exception:
            self.logger.exception(f"{indent}Failure during solve; executing directly as fallback")
            return self.executor.execute(task)
