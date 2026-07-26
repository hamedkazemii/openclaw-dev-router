import json
import datetime
from classifier import Classifier
from risk_engine import RiskEngine


class ModelRouter:
    """
    OpenClaw Development Model Router v2.0

    Capability-based provider-aware LLM orchestration layer.
    Routes tasks to the most appropriate model based on task capability,
    with backward compatibility for v1.5 complexity-based output fields.
    """

    def __init__(self):
        self.classifier = Classifier()
        self.risk_engine = RiskEngine()
        with open("models_config.json", "r") as f:
            self.config = json.load(f)

    def route(self, request: str):
        """
        Route a request to the best model.

        Returns a dict with v1.5 backward-compatible fields AND v2.0
        provider-aware fields.
        """
        # --- Classification ---
        task_type, op, complexity = self.classifier.classify(request)
        risk = self.risk_engine.calculate_risk(request, task_type)

        # --- v1.5 Backward-compat model lookup ---
        bc = self.config["backward_compat"].get(complexity, self.config["backward_compat"]["simple"])
        bc_provider = self.config["providers"][bc["provider"]]
        bc_model = bc_provider["models"][bc["model"]]
        selected_legacy_name = bc_model["name"]
        legacy_cost = bc_model["cost_level"]

        # --- v2.0 Capability-based routing ---
        policy = self.config["routing_policy"].get(
            task_type, self.config["routing_policy"]["coding"]
        )
        primary = policy["primary"]
        primary_provider = self.config["providers"][primary["provider"]]
        primary_model = primary_provider["models"][primary["model"]]

        selected_provider = primary["provider"]
        selected_model_key = primary["model"]
        selected_model_id = primary_model["model_id"]
        selected_model_name = primary_model["name"]
        selected_cost = primary_model["cost_level"]

        # --- Build fallback chain ---
        fallback_chain = []
        fallback_providers = []
        for fb in policy.get("fallback", []):
            fb_provider = self.config["providers"][fb["provider"]]
            fb_model = fb_provider["models"][fb["model"]]
            fallback_chain.append(fb_model["model_id"])
            fallback_providers.append({
                "provider": fb["provider"],
                "model": fb["model"],
                "model_id": fb_model["model_id"],
                "name": fb_model["name"]
            })

        # --- v1.5 fallback (human-friendly name) ---
        legacy_fallback = self._get_legacy_fallback(complexity)

        # --- Assemble output ---
        output = {
            # v2.0 provider-aware fields
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "task_type": task_type,
            "operation": op,
            "complexity": complexity,
            "risk_level": risk,
            "selected_provider": selected_provider,
            "selected_model_key": selected_model_key,
            "selected_model_id": selected_model_id,
            "openclaw_model_id": selected_model_id,
            "selected_model_name": selected_model_name,
            "cost_level": selected_cost,
            "confidence": 0.92,
            "fallback_chain": fallback_chain,
            "fallback_providers": fallback_providers,
            "reason": [
                f"Capability '{task_type}' routed to {selected_provider}/{selected_model_key} ({selected_model_id})",
                f"Complexity={complexity} risk={risk} via policy.primary"
            ],

            # v1.5 backward-compatible fields
            "selected_model": selected_legacy_name,
            "fallback_model": legacy_fallback,
        }

        # --- Decision logging ---
        with open("decision_logs.jsonl", "a") as f:
            f.write(json.dumps(output) + "\n")

        return output

    def _get_legacy_fallback(self, complexity: str) -> str:
        """v1.5 backward-compat: return human-friendly fallback model name."""
        # Complexity → priority mapping from v1.5
        priority_map = {"simple": 1, "medium": 2, "large": 3, "expert": 4}
        current_priority = priority_map.get(complexity, 1)

        # Walk backward_compat entries to find next lower-priority model
        fallback = None
        for comp, entry in self.config["backward_compat"].items():
            comp_priority = priority_map.get(comp, 99)
            if comp_priority == current_priority + 1:
                provider = self.config["providers"][entry["provider"]]
                model = provider["models"][entry["model"]]
                fallback = model["name"]
                break

        return fallback or "Gemini 3.1 Flash Lite"
