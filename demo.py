import sys
import os

# Ensure the module can be imported
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from rlm.sandbox import Sandbox
from rlm.sub_agent import SubAgentRunner
from rlm.orchestrator import Orchestrator
from rlm.verifier import Verifier
from rlm.audit_logger import AuditLogger

class MockLLMClient:
    def complete(self, snippet: str, directive: str) -> str:
        print(f"-> [Sub-agent] directive: '{directive}'")
        print(f"-> [Sub-agent] snippet size: {len(snippet)} chars")
        return """{
            "has_bug": true,
            "confidence": 0.98,
            "explanation": "Calculations miss validation logic.",
            "suggested_fix": "add boundary checks.",
            "evidence": ["line 3"]
        }"""

def run_demo():
    print("====================================================")
    print("       RLM ENGINE v1 EXECUTION DEMO")
    print("====================================================\n")
    
    # 1. Initialize Docker Sandbox pointing to current directory
    print("[1] Spawning containerized Docker sandbox (read-only mount)...")
    sandbox = Sandbox(repo_path=os.getcwd())
    
    try:
        # 2. Run simple Python script inside Docker
        print("[2] Executing Python command inside sandbox...")
        res = sandbox.execute_python("import sys; print('REPL Python Version:', sys.version)")
        print("    Repl Output:", res.get("stdout", "").strip())
        
        # 3. Spawn Sub-agent and validate JSON output schema
        print("\n[3] Querying a recursive Sub-agent for snippet code evaluation...")
        llm = MockLLMClient()
        runner = SubAgentRunner(llm_client=llm)
        sub_res = runner.run_sub_agent(
            snippet="def calc(x): return 100 / x",
            directive="Is there a division-by-zero check here?"
        )
        print("    Sub-agent Evaluation Result:")
        print("    - Has Bug:", sub_res["has_bug"])
        print("    - Confidence:", sub_res["confidence"])
        print("    - Suggested Fix:", sub_res["suggested_fix"])
        
        # 4. Verification Check Fallback
        print("\n[4] Initializing Verification check on patched code...")
        verifier = Verifier(sandbox=sandbox)
        val_res = verifier.verify_patch(patch="diff --git file", test_target=None)
        print("    Verification Status:", val_res["type"])
        print("    Verification Output:", val_res["logs"].strip())
        
        # 5. Audit Logging Report
        print("\n[5] Compiling final hierarchical Audit Log report...")
        logger = AuditLogger()
        logger.log_event("repl_command", {"command": "python3 /tmp/run.py"})
        logger.log_event("sub_agent_call", {
            "directive": "division-by-zero check",
            "snippet": "def calc(x): return 100 / x",
            "result": sub_res
        })
        report = logger.generate_trace_report()
        print(f"    Total Events Logged: {len(report['events'])}")
        print(f"    Sub-agent runs tracked: {len(report['sub_agent_runs'])}")
        
    finally:
        print("\n[6] Stopping and tearing down the Docker container...")
        sandbox.close()
        print("    Done. Sandbox container successfully removed.")
    
    print("\n====================================================")
    print("         DEMO EXECUTED SUCCESSFULLY")
    print("====================================================")

if __name__ == "__main__":
    run_demo()
