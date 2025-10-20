# Sentient-ROMA: Simple Research Agent using ROMA Architecture

A minimal, educational implementation of a research agent based on the ROMA (Recursive-Open-Meta-Agent) framework. It demonstrates recursive task decomposition, execution, and aggregation to answer research queries.

Reference: `https://github.com/sentient-agi/ROMA`

## Project Goals
- Understand ROMA’s recursive plan→execute→aggregate loop
- Keep the implementation simple and readable
- Make the recursive flow easy to trace via logging

## Architecture Overview

ROMA components used here:
- **Atomizer** (`src/core/atomizer.py`): Decides if a task is atomic (directly executable) or complex (needs subtasks)
- **Planner** (`src/core/planner.py`): Breaks complex tasks into smaller, parallelizable subtasks
- **Executor** (`src/core/executor.py`): Executes atomic tasks using tools (web search, LLM)
- **Aggregator** (`src/core/aggregator.py`): Synthesizes multiple subtask results into a coherent answer
- **ResearchAgent** (`src/agents/research_agent.py`): Orchestrates the recursive solve() loop

Recursive flow:
```python
if is_atomic(task):
    return execute(task)
else:
    subtasks = plan(task)
    results = [solve(subtask) for subtask in subtasks]
    return aggregate(results)
```

## Repository Structure
```
Sentient-ROMA/
├── .env                    # Your local secrets (ignored by git)
├── .gitignore
├── requirements.txt
├── README.md
├── src/
│   ├── agents/
│   │   └── research_agent.py
│   ├── core/
│   │   ├── atomizer.py
│   │   ├── planner.py
│   │   ├── executor.py
│   │   └── aggregator.py
│   ├── tools/
│   │   ├── llm_client.py
│   │   └── web_search.py
│   └── utils/
│       └── logger.py
├── examples/
│   └── basic_research.py
└── tests/
    └── __init__.py
```

## Requirements
- Python 3.10+
- API Keys:
  - `OPENAI_API_KEY` for LLM (OpenAI SDK)
  - `TAVILY_API_KEY` for web search (Tavily API)

Install Python packages:
```
openai
requests
python-dotenv
pydantic
rich
tavily-python
```
(Already captured in `requirements.txt`)

## Setup
1) Clone and enter the repo
```bash
git clone https://github.com/NorthCommits/Sentient-ROMA-Project.git
cd Sentient-ROMA-Project
```

2) Create a virtual environment and install deps
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

3) Create `.env` with your keys
```bash
OPENAI_API_KEY=your_openai_key
TAVILY_API_KEY=your_tavily_key
LOG_LEVEL=INFO
MAX_RECURSION_DEPTH=3
```
Note: `.env` is git-ignored so your secrets stay local.

## Run
Use the example script (set `PYTHONPATH` so `src/` is importable):
```bash
export PYTHONPATH=$(pwd)
python examples/basic_research.py
```
You’ll see detailed logs of the recursive process and final synthesized answers.

Example queries executed by `examples/basic_research.py`:
- What is ROMA framework?
- Compare Python and JavaScript for web development
- Research the latest developments in AI agents

## How It Works (Brief)
- The agent checks if a task is atomic (e.g., a single search or a simple question). If yes, it executes directly.
- For complex tasks (e.g., comparisons, multi-part research), the planner creates subtasks. The agent recursively solves each subtask and then aggregates.
- Web search uses Tavily; synthesis and planning use an LLM.

## Notes and Options
- Subtasks are executed sequentially for clarity. You can parallelize with asyncio/threading if desired.
- If a subtask fails, the agent continues and aggregates what it has.
- Logging verbosity is controlled via `LOG_LEVEL` (e.g., `INFO`, `DEBUG`).

## Testing
This project includes a placeholder `tests/` directory. Suggested tests to add:
- Atomizer: atomic vs complex classification
- Planner: generates reasonable subtasks
- Executor: web search + LLM paths succeed
- Aggregator: coherent synthesis of multiple results
- ResearchAgent: handles both simple and complex queries

Run your tests (example with pytest):
```bash
pip install pytest
export PYTHONPATH=$(pwd)
pytest -q
```

## Reference
- ROMA (Recursive-Open-Meta-Agent): `https://github.com/sentient-agi/ROMA`

## License
Educational example. Adapt as needed for your use case.
