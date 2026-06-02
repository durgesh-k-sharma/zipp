# RLM (Recursive Language Model) Engine

A coding-first agent implementation of the **Recursive Language Model** execution pattern. This repository treats the target codebase as an external environment, manipulating and programmatically inspecting it via a sandboxed Docker REPL instead of stuffing it directly into the LLM context window.

## Features

- **Sandboxed Python REPL**: A secure, isolated container (Python 3.12-slim) per execution task with no network access (`--network none`) and read-only workspace bounds.
- **Recursive Sub-agent Runner**: Spawns read-only helper agents constrained to targeted codebase snippets returning strict JSON-structured evaluation findings.
- **Verification Loop**: Auto-discovers and runs tests in the sandbox, performing up to 2 repair cycles on test failures. Falls back to static AST compilation checks if no test suites exist.
- **Hard Resource Budgets**: Strictly caps maximum recursion depth (depth = 1), sub-calls (max 5), wall-clock limits (180s), and token usage (80k–100k limits).
- **Hierarchical Audit Logger**: Records every trace operation, keeping the code verification history clean and auditable.

## Getting Started

### Prerequisites

- Python 3.12+
- Docker (ensure the daemon is running)
- pytest (for testing)

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/durgesh-k-sharma/zipp.git
   cd zipp
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running Tests

Execute all behavioral test suites to confirm environment capability:
```bash
PYTHONPATH=. pytest tests/
```

### Usage Example

```python
from rlm.sandbox import Sandbox
from rlm.sub_agent import SubAgentRunner
from rlm.orchestrator import Orchestrator

# Spin up a containerized execution sandbox
sandbox = Sandbox(repo_path="/path/to/target/project")

try:
    # Initialize the sub-agent validation gateway and engine
    runner = SubAgentRunner(llm_client=your_llm_client)
    orchestrator = Orchestrator(sandbox=sandbox, sub_agent_runner=runner)
    
    # Execute the query
    result = orchestrator.run_task(query="Fix bug in parsing calculations")
    print("Orchestration Result Status:", result["status"])
finally:
    sandbox.close()
```

## Architecture

For more details on key architecture designs and decisions, refer to:
- [CONTEXT.md](CONTEXT.md) (Glossary & Design guidelines)
- [ADR 0001: RLM System Architecture & Bounded Execution](docs/adr/0001-rlm-system-architecture.md)

## License
MIT
