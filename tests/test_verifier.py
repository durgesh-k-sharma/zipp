import pytest
from unittest.mock import MagicMock
from rlm.verifier import Verifier

def test_verify_patch_runs_tests_successfully():
    # Mock sandbox
    mock_sandbox = MagicMock()
    # Mock test run output success
    mock_sandbox.run_command.return_value = {
        "exit_code": 0,
        "stdout": "1 passed in 0.01s",
        "stderr": ""
    }
    
    verifier = Verifier(sandbox=mock_sandbox)
    result = verifier.verify_patch(patch="diff --git a/src.py", test_target="pytest")
    
    assert result["verified"] is True
    assert result["type"] == "dynamic"
    assert mock_sandbox.run_command.called

def test_verify_patch_repair_loop():
    mock_sandbox = MagicMock()
    # First call fails (exit code 1), second call succeeds (exit code 0)
    mock_sandbox.run_command.side_effect = [
        {"exit_code": 1, "stdout": "Test failed: AssertionError", "stderr": ""},
        {"exit_code": 0, "stdout": "All tests passed", "stderr": ""}
    ]
    
    # We pass a mock repair function that returns the corrected patch string
    mock_repair_fn = MagicMock(return_value="diff --git corrected")
    
    verifier = Verifier(sandbox=mock_sandbox)
    result = verifier.verify_patch(
        patch="diff --git original",
        test_target="pytest",
        repair_fn=mock_repair_fn
    )
    
    assert result["verified"] is True
    assert result["patch_used"] == "diff --git corrected"
    assert mock_repair_fn.call_count == 1
    assert mock_sandbox.run_command.call_count == 2

def test_verify_patch_static_fallback():
    mock_sandbox = MagicMock()
    # Mock compile checks running in sandbox
    mock_sandbox.execute_python.return_value = {
        "exit_code": 0,
        "stdout": "Syntax OK",
        "stderr": ""
    }
    
    verifier = Verifier(sandbox=mock_sandbox)
    result = verifier.verify_patch(
        patch="diff --git original",
        test_target=None  # No test targets found
    )
    
    assert result["verified"] is False
    assert result["type"] == "unverified"
    assert mock_sandbox.execute_python.called


