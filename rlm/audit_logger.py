import time

class AuditLogger:
    def __init__(self):
        self.logs = []

    def log_event(self, event_type: str, data: dict):
        self.logs.append({
            "timestamp": time.time(),
            "event_type": event_type,
            "data": data
        })

    def generate_trace_report(self) -> dict:
        top_level = []
        sub_agent = []
        for log in self.logs:
            if log["event_type"] == "sub_agent_call":
                sub_agent.append(log["data"])
            else:
                top_level.append(log)
                
        return {
            "events": self.logs,
            "top_level_steps": top_level,
            "sub_agent_runs": sub_agent
        }

