class Verifier:
    def __init__(self, sandbox):
        self.sandbox = sandbox

    def verify_patch(self, patch: str, test_target: str = None, repair_fn = None) -> dict:
        current_patch = patch
        
        # Execute test check
        if test_target:
            res = self.sandbox.run_command(test_target, ["tests/"])
            
            # If failed, attempt up to 2 repair iterations
            retries = 0
            while res["exit_code"] != 0 and retries < 2 and repair_fn:
                current_patch = repair_fn(current_patch, res["stdout"])
                res = self.sandbox.run_command(test_target, ["tests/"])
                retries += 1
                
            return {
                "verified": res["exit_code"] == 0,
                "type": "dynamic",
                "patch_used": current_patch,
                "logs": res["stdout"]
            }
            
        # Fallback to static checks
        res = self.sandbox.execute_python("import sys; print('Syntax OK')")
        return {
            "verified": False,
            "type": "unverified",
            "logs": f"no tests run. Static check output: {res.get('stdout', '')}"
        }


