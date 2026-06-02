# Product Requirements Document: Recursive Language Model (RLM) Engine v1

## Problem Statement
Traditional AI coding agents degrade in accuracy, reliability, and cost-efficiency when forced to process large repositories directly within the base model's context window. "Vibe coding" setups lack structured validation, leading to silent failures, syntax breakages, and endless execution loops without human oversight or checkable traces.

## Solution
Build a coding-first agent implementing the Recursive Language Model (RLM) execution architecture. The agent manages large codebases by keeping the repository as an external environment, programmatically querying it via a sandboxed Python REPL, spawning specialized read-only sub-agents to examine code snippets, and iteratively verifying patches using a test-feedback repair loop under strict resource ceilings.

## User Stories
1. As a software developer, I want to point the RLM agent at a repository and issue a bug fix request, so that I can automatically obtain a verified fix without manual search.
2. As a software developer, I want the agent to use a read-only sandboxed REPL to query code symbols, run grep searches, and inspect file trees, so that the main agent context remains uncluttered.
3. As a project auditor, I want to view a step-by-step trace of which files the agent inspected, what specific sub-calls were made, and which tests were run, so that I can audit and trust the final patch.
4. As a billing administrator, I want the system to enforce hard ceilings on total run time, recursion depth, and token consumption, so that task runs do not result in runaway API costs.
5. As a developer, I want the agent to automatically locate and execute tests against proposed edits, so that I don't receive patches that break existing codebase behaviors.
6. As a developer working on a repository without tests, I want the agent to run static checks (syntax parsing, linting, typechecking) and mark the patch clearly as "unverified," so that I am warned of the lack of test confirmation.
7. As a system administrator, I want the REPL sandbox to run without network access, so that execution of untrusted repository setups is fully isolated and secure.

## Implementation Decisions
- **Sandboxed REPL**: Per-task containerized Python 3.12 Docker execution environment. The repository is mounted read-only, and writes are restricted to a temporary workspace. A defined RPC/API exposes core tools (`run_python`, `read_file`, `grep`, `list_tree`, `git_diff`, `run_command`).
- **Sub-agent Contract**: Invoked synchronously by the Root Orchestrator with a single code snippet and a narrow directive. Sub-agents are read-only, have no tool execution capabilities, and return a strict JSON output matching:
  ```json
  {
    "has_bug": "boolean",
    "confidence": "number",
    "explanation": "string",
    "suggested_fix": "string",
    "evidence": ["string"]
  }
  ```
- **Verification Loop**: Auto-discovers and executes tests. Up to 2 retries are triggered on failed tests to repair the patch based on error log feedback. When test suites are unavailable, the engine falls back to python AST parsing and type checks.
- **Guardrails**:
  - Max Recursion Depth: 1
  - Max Sub-agent Calls: 5
  - Max Verification Retries: 2
  - Timeout: 180 seconds
  - Total token limit: 80k soft cap, 100k hard cap
  - Per-subcall output cap: 1.5k tokens

## Testing Decisions
- **Orchestration Tests**: Validate that the Root Orchestrator triggers correct tool workflows, invokes sub-agents properly when snippets require parsing, compiles test results, and correctly formats the final diff output.
- **Sandbox Boundary Tests**: Verify Docker execution limits. Test scripts that attempt network access, unauthorized shell operations, or writes outside of allowed paths, ensuring they are blocked.
- **JSON Serialization Tests**: Assert that the orchestrator accurately handles, parses, and handles retries for malformed or missing key JSON inputs from mock sub-agent runs.

## Out of Scope
- Support for multi-depth recursion (>1).
- Non-Python runtimes for primary REPL scripting.
- External API calls or network access during agent execution inside the sandbox.
- Real-time user intervention loops during run trajectories (batch/offline completion only).

## Further Notes
If any resource boundary is triggered during execution, the agent must halt instantly, package the best-known patch state, and label it clearly as "partially verified" or "unverified."
