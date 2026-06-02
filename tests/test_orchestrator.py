import pytest
from unittest.mock import MagicMock
from rlm.orchestrator import Orchestrator

def test_run_task_orchestration_success():
    # Mock dependencies
    mock_sandbox = MagicMock()
    mock_sandbox.execute_python.return_value = {
        "exit_code": 0,
        "stdout": "analysis complete",
        "stderr": ""
    }
    
    mock_sub_agent_runner = MagicMock()
    mock_sub_agent_runner.run_sub_agent.return_value = {
        "has_bug": True,
        "confidence": 0.9,
        "explanation": "Mock explanation",
        "suggested_fix": "Mock fix",
        "evidence": []
    }
    
    orchestrator = Orchestrator(sandbox=mock_sandbox, sub_agent_runner=mock_sub_agent_runner)
    result = orchestrator.run_task(query="Fix bug in calculation")
    
    # Assert successful orchestration output
    assert result["status"] == "success"
    assert "patch" in result
    assert mock_sandbox.execute_python.called

def test_run_task_recursion_limit():
    mock_sandbox = MagicMock()
    mock_sandbox.execute_python.return_value = {"exit_code": 0, "stdout": "", "stderr": ""}
    
    mock_sub_agent_runner = MagicMock()
    mock_sub_agent_runner.run_sub_agent.return_value = {
        "has_bug": True,
        "confidence": 0.5,
        "explanation": "recursive step",
        "suggested_fix": "",
        "evidence": []
    }
    
    orchestrator = Orchestrator(sandbox=mock_sandbox, sub_agent_runner=mock_sub_agent_runner)
    
    # We will mock the inner loop logic to simulate spawning 6 sub-agents
    # Ensure it handles the cap gracefully, returning partially verified
    result = orchestrator.run_task(query="Perform recursive scanning", max_subcalls=6)
    
    assert result["status"] == "partially_verified"
    assert orchestrator.sub_call_count == 5

def test_run_task_token_budget():
    mock_sandbox = MagicMock()
    mock_sandbox.execute_python.return_value = {"exit_code": 0, "stdout": "", "stderr": ""}
    
    mock_sub_agent_runner = MagicMock()
    mock_sub_agent_runner.run_sub_agent.return_value = {
        "has_bug": True,
        "confidence": 0.5,
        "explanation": "normal",
        "suggested_fix": "",
        "evidence": []
    }
    
    orchestrator = Orchestrator(sandbox=mock_sandbox, sub_agent_runner=mock_sub_agent_runner)
    # Simulate token usage passing 100k
    orchestrator.total_tokens_used = 101000
    
    result = orchestrator.run_task(query="Fixed query")
    assert result["status"] == "partially_verified"


