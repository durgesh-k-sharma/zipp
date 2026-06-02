**Product thesis**
Build a coding-first agent that handles giant repos the way the paper handles giant prompts: treat the repo as an external environment, use a persistent sandboxed REPL to inspect it programmatically, and let the root agent recursively spawn smaller sub-calls on targeted snippets before composing a final patch or answer. The paper’s core claim is that this RLM pattern scales far beyond the base context window and outperforms common long-context scaffolds on CodeQA, BrowseComp+, OOLONG, and OOLONG-Pairs, including the 10M+ token regime. ([arXiv][1])

**What ships in v1**
A user points the agent at a repo, asks for a bug fix, refactor, or codebase question, and gets back a traceable answer: files inspected, recursive branches explored, tests run, and a patch or explanation. The UI should expose the recursion tree, the snippets each sub-call saw, and the final merge step so users can audit why the agent did what it did. That product shape matches the paper’s observed behavior: code-based filtering, recursive decomposition, and stitched-together outputs for long responses. ([arXiv][1])

**Architecture**
Root orchestrator → sandboxed REPL → file/search tools → sub-agent API → verifier/test runner. Keep recursion depth at 1 for launch, make sub-calls cheap and bounded, and add hard budgets on token spend, wall-clock time, and number of recursive calls. That launch shape is consistent with the paper’s own setup: synchronous sub-calls inside a Python REPL, max recursion depth of one, and a note that async sub-calls, sandboxed REPLs, and deeper recursion are future work. ([arXiv][1])

**Why this beats “just use bigger context”**
The paper’s central argument is that long prompts should not be forced through the transformer directly, because performance degrades with both length and task complexity; instead, the prompt should live in the environment and be manipulated symbolically. The ablation also shows the REPL alone helps with long inputs, but recursive sub-calls matter on information-dense tasks like OOLONG and OOLONG-Pairs. ([arXiv][1])

**Risks**
Tail cost can spike when trajectories get long, so product guardrails need to prefer early stopping, batching, and verifier-backed exits over “thinking forever.” The paper also found model-specific behavior mattered enough that the same system prompt had to be adjusted for Qwen3-Coder to avoid too many recursive calls, which argues for per-model policy tuning rather than one universal prompt. ([arXiv][1])

**Definition of done**
The product is real when it can solve repo-scale tasks that exceed context limits, produce auditable traces, and beat a non-recursive code agent on accuracy, median cost, and user trust. That is the practical translation of the paper’s claim that RLMs outperform base models and common agent scaffolds while staying comparable or cheaper on many long-context tasks. ([arXiv][1])

**Grill-me line**
This is not “more context.” It is an execution model: move the corpus out of tokens, let the model inspect it like data, recurse only where semantic compression is needed, and keep every step observable. ([arXiv][1])

[1]: https://arxiv.org/html/2512.24601v1 "Recursive Language Models"

