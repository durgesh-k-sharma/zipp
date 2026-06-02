# ADR 0001: RLM System Architecture & Bounded Execution

## Status
Accepted

## Context
We are implementing a coding-first agent based on the Recursive Language Models (RLM) pattern described in the arXiv paper. To make this product safe, scalable, and cost-controlled for repository-scale tasks, we need to establish execution environments, sub-agent communication policies, verification gates, and absolute budget boundaries.

## Decision
We will adhere to the following architecture for the v1 implementation:

1. **Sandboxed REPL**: Built as a containerized Python 3.12 Docker environment per task. The repository is mounted read-only, and file writes are restricted to a small scratch space. No network access is permitted. Interaction is structured through typed tools (`run_python`, `read_file`, `grep`, `list_tree`, `git_diff`, `run_command`) rather than a raw shell.
2. **Sub-agent Boundary**: Invoked synchronously with a single code snippet and a narrow directive. Sub-agents have no tool access, cannot spawn recursive sub-agents, and must output strict, structured JSON representing their evaluation findings (e.g. `has_bug`, `suggested_fix`, `evidence`).
3. **Verification Loop**: Auto-discovers and runs existing repository tests. Failure logs are fed back into repair cycles. If no tests exist, the system degrades to static check passes (syntax parsing, linting, typechecking) and labels output patches as "unverified".
4. **Bounded Execution**: Hard constraints are enforced to cap token cost and runtime:
   - Max Recursion Depth: 1
   - Max Sub-agent Calls: 5
   - Max Verification Retries: 2
   - Wall-clock Limit: 180 seconds
   - Total Tokens: 80k soft cap, 100k hard limit
   - Sub-agent Output Cap: 1.5k tokens

## Consequences
- Single-depth recursion ensures predictable execution costs and prevents runaway sub-agents.
- Structuring REPL interaction through typed API tools allows clean auditing and logs.
- Automatic verification provides a high quality gate when tests are available, but graceful degradation allows the agent to function on untested repositories.
