# Glossary

## Recursive Language Model (RLM)
An execution model where a target repository/prompt is treated as an external environment rather than loaded directly into context. The model inspects it programmatically via a sandboxed REPL and recursively spawns sub-agents to inspect smaller snippets before composing a final output.

## Sandboxed REPL
A secure, containerized Python 3.12 execution environment spawned per task. The repository is mounted read-only, and writes are constrained to a small scratch space. Runs with hard limits on time, memory, file writes, subprocesses, and no network access. Exposes structured tools (`run_python`, `read_file`, `grep`, `list_tree`, `git_diff`, `run_command`) rather than a raw terminal.

## Root Orchestrator
The top-level agent that receives the user task, initializes the Sandboxed REPL, executes inspection scripts, coordinates recursive sub-agent runs, and synthesizes the final patch or answer.

## Verification Loop
A feedback loop run by the Root Orchestrator within the Sandboxed REPL. It first attempts auto-discovering and executing relevant repository tests. If tests fail, it parses the failure logs to guide patch repair. If no tests exist, it falls back to static checks (syntax parsing, linting, importing, typechecking) and labels the final patch as "unverified".


## Bounded Execution (Guardrails)
To prevent runaway loops and runaway token costs, the system enforces the following hard limits:
- **Max Recursion Depth**: 1
- **Max Sub-agent Calls**: 5
- **Max Verification Retries**: 2
- **Wall-clock Timeout**: 180 seconds
- **Total Token Budget**: 80k soft target, 100k hard limit
- **Per-subcall Output Budget**: 1.5k tokens
- **Fallback Rule**: If any limit is reached, execution halts immediately and returns the best known patch, labeled "partially verified" or "unverified".

## Sub-agent
A lightweight agent spawned by the Root Orchestrator to inspect or process a specific, targeted snippet of the codebase. It operates under strict constraints:

- **No tool access**: Only receives the snippet itself and a narrow directive.
- **Strict output schema**: Returns valid JSON matching a structured format (e.g. `has_bug`, `confidence`, `explanation`, `suggested_fix`, `evidence`).
- **Bounded execution**: No tool execution, no writing capability, and no recursive sub-agent spawning allowed.

