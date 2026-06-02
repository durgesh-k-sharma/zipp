import json

class SubAgentRunner:
    def __init__(self, llm_client=None):
        self.llm_client = llm_client

    def run_sub_agent(self, snippet: str, directive: str, context_budget: int = 1500) -> dict:
        response_text = self.llm_client.complete(snippet=snippet, directive=directive)
        
        # Enforce maximum response text length boundary
        # A conservative proxy for 1.5k tokens is ~6000 characters
        if len(response_text) > 6000:
            raise ValueError("Output token limit exceeded")
            
        try:
            data = json.loads(response_text)
        except json.JSONDecodeError:
            raise ValueError("Malformed JSON in sub-agent response")
            
        required_keys = {"has_bug", "confidence", "explanation", "suggested_fix", "evidence"}
        if not required_keys.issubset(data.keys()):
            raise ValueError("Missing required keys in sub-agent response")
            
        return data


