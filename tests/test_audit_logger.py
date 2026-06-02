import pytest
from rlm.audit_logger import AuditLogger

def test_audit_logger_records_and_reports_events():
    logger = AuditLogger()
    logger.log_event("repl_command", {"command": "python3", "exit_code": 0})
    logger.log_event("sub_agent_query", {"directive": "Find bug", "response": {}})
    
    report = logger.generate_trace_report()
    
    assert len(report["events"]) == 2
    assert report["events"][0]["event_type"] == "repl_command"
    assert report["events"][1]["event_type"] == "sub_agent_query"

def test_audit_logger_groups_nested_traces():
    logger = AuditLogger()
    # Add top-level steps
    logger.log_event("repl_command", {"command": "git diff"})
    
    # Add sub-agent trace scope
    logger.log_event("sub_agent_call", {
        "directive": "Check syntax bounds",
        "snippet": "def x(): pass",
        "result": {"has_bug": False, "evidence": ["line 1"]}
    })
    
    report = logger.generate_trace_report()
    
    # Assert hierarchical layout groupings
    assert "top_level_steps" in report
    assert "sub_agent_runs" in report
    assert len(report["top_level_steps"]) == 1
    assert len(report["sub_agent_runs"]) == 1
    assert report["sub_agent_runs"][0]["directive"] == "Check syntax bounds"

