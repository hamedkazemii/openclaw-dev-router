
class RiskEngine:
    def calculate_risk(self, request: str, task_type: str):
        request_lower = request.lower()
        if any(w in request_lower for w in ["database", "migration", "security", "architecture"]):
            return "high"
        elif any(w in request_lower for w in ["services", "api", "integration", "multiple"]):
            return "medium"
        else:
            return "low"
