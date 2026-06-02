import pytest
from unittest.mock import MagicMock
from rlm.sub_agent import SubAgentRunner

def test_run_sub_agent_success():
    # Mock LLM client returning a valid structured JSON response string
    mock_llm = MagicMock()
    mock_llm.complete.return_value = """{
        "has_bug": true,
        "confidence": 0.95,
        "explanation": "Function index out of bounds.",
        "suggested_fix": "Change index constraint check.",
        "evidence": ["line 10", "index > len"]
    }"""
    
    runner = SubAgentRunner(llm_client=mock_llm)
    result = runner.run_sub_agent(
        snippet="def get_item(arr, idx): return arr[idx]",
        directive="Does this handle out of bounds checks?"
    )
    
    assert result["has_bug"] is True
    assert result["confidence"] == 0.95
    assert result["explanation"] == "Function index out of bounds."
    assert result["suggested_fix"] == "Change index constraint check."
    assert result["evidence"] == ["line 10", "index > len"]

def test_run_sub_agent_missing_keys():
    mock_llm = MagicMock()
    # Missing 'has_bug' key in response JSON
    mock_llm.complete.return_value = """{
        "confidence": 0.8,
        "explanation": "Missing critical checks.",
        "suggested_fix": "Add checks.",
        "evidence": []
    }"""
    
    runner = SubAgentRunner(llm_client=mock_llm)
    with pytest.raises(ValueError, match="Missing required keys in sub-agent response"):
        runner.run_sub_agent(snippet="def f(): pass", directive="Check bounds")

def test_run_sub_agent_malformed_json():
    mock_llm = MagicMock()
    mock_llm.complete.return_value = "This is not valid JSON string."
    
    runner = SubAgentRunner(llm_client=mock_llm)
    with pytest.raises(ValueError, match="Malformed JSON in sub-agent response"):
        runner.run_sub_agent(snippet="def f(): pass", directive="Check bounds")

def test_run_sub_agent_output_limit():
    mock_llm = MagicMock()
    # Mocking extremely large content (e.g. over 6000 characters, exceeding 1.5k token limit roughly)
    mock_llm.complete.return_value = """{{
        "has_bug": true,
        "confidence": 0.9,
        "explanation": "{explanation}",
        "suggested_fix": "Fix.",
        "evidence": []
    }}""".format(explanation="X" * 7000)
    
    runner = SubAgentRunner(llm_client=mock_llm)
    with pytest.raises(ValueError, match="Output token limit exceeded"):
        runner.run_sub_agent(snippet="def f(): pass", directive="Check bounds")



