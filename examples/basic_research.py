import os
import time
from dotenv import load_dotenv

from src.agents.research_agent import ResearchAgent
from src.utils.logger import get_logger


def main():
    load_dotenv()
    logger = get_logger("examples.basic_research")

    agent = ResearchAgent()

    queries = [
        "What is ROMA framework?",
        "Compare Python and JavaScript for web development",
        "Research the latest developments in AI agents"
    ]

    for q in queries:
        logger.info("\n============================================")
        logger.info(f"Query: {q}")
        start = time.time()
        result = agent.run(q)
        duration = time.time() - start
        logger.info(f"Result ({duration:.2f}s):\n{result}\n")


if __name__ == "__main__":
    main()
