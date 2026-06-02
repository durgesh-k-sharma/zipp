import pytest
import os
import tempfile
from rlm.sandbox import Sandbox

def test_execute_python_returns_stdout():
    # Setup a mock/temp repo directory
    with tempfile.TemporaryDirectory() as temp_repo:
        # Create a dummy file in the repo to make it valid
        with open(os.path.join(temp_repo, "dummy.txt"), "w") as f:
            f.write("hello")
            
        # Initialize Sandbox
        sandbox = Sandbox(repo_path=temp_repo)
        try:
            # Execute simple python code
            result = sandbox.execute_python("print('hello world')")
            
            # Assert stdout is captured
            assert result["exit_code"] == 0
            assert result["stdout"].strip() == "hello world"
            assert not result["stderr"]
        finally:
            sandbox.close()

def test_run_command_blocks_unauthorized_commands():
    with tempfile.TemporaryDirectory() as temp_repo:
        sandbox = Sandbox(repo_path=temp_repo)
        try:
            # pytest, git, rg should be allowed; curl, rm, etc. should be blocked
            res_allowed = sandbox.run_command("git", ["status"])
            # In mock mode, we expect it to return a payload (we will refine git mock shortly)
            assert res_allowed is not None
            
            # An unauthorized command must raise a ValueError or return blocked status
            with pytest.raises(ValueError, match="Command 'curl' is not allowlisted"):
                sandbox.run_command("curl", ["https://google.com"])
        finally:
            sandbox.close()

def test_execute_python_timeout():
    with tempfile.TemporaryDirectory() as temp_repo:
        # Set a short timeout of 1 second for this test
        sandbox = Sandbox(repo_path=temp_repo, timeout_seconds=1)
        try:
            result = sandbox.execute_python("import time; time.sleep(3)")
            assert result["exit_code"] == -1
            assert "Timeout expired" in result["stderr"]
        finally:
            sandbox.close()

def test_repository_read_only():
    with tempfile.TemporaryDirectory() as temp_repo:
        # Create a file in the repo
        target_file = os.path.join(temp_repo, "src_file.py")
        with open(target_file, "w") as f:
            f.write("# original code")
            
        sandbox = Sandbox(repo_path=temp_repo)
        try:
            # Attempting to write or modify target_file inside execute_python should fail
            code = f"""
try:
    with open('{target_file}', 'w') as f:
        f.write('unauthorized write')
except Exception as e:
    print('WRITE_FAILED:', type(e).__name__)
"""
            result = sandbox.execute_python(code)
            # We expect the write to raise a permission/read-only filesystem exception
            # In our current local sandbox without Docker integration, this will succeed.
            # So this test should fail on our current local implementation.
            assert "WRITE_FAILED" in result["stdout"] or result["exit_code"] != 0
        finally:
            sandbox.close()



