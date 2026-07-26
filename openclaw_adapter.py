"""
openclaw_adapter.py - OpenClaw Execution Adapter for Model Router v2.0

Generates executable openclaw CLI commands from router decisions.
"""


class OpenClawAdapter:
    """
    Adapter that converts model-router decisions into executable
    openclaw agent CLI commands.
    """

    DEFAULT_AGENT = "boursepilot-dev"

    def __init__(self, agent: str = None):
        self.agent = agent or self.DEFAULT_AGENT

    def build_command(self, decision: dict, task_description: str = None) -> str:
        """
        Build an openclaw agent CLI command from a router decision dict.

        Args:
            decision: Router output dict with 'openclaw_model_id' and related fields.
            task_description: Optional human-readable task string.

        Returns:
            Shell command string ready for execution.
        """
        model_id = decision.get("openclaw_model_id", decision.get("selected_model_id", ""))
        provider = decision.get("selected_provider", "openrouter")

        # Validate required fields
        if not model_id:
            raise ValueError("Decision dict missing 'openclaw_model_id' or 'selected_model_id'")

        parts = [
            "openclaw agent",
            f"  --agent {self.agent}",
            f"  --model {model_id}",
        ]

        if task_description:
            # Escape the task description for shell safety
            safe_desc = task_description.replace("'", "'\"'\"'")
            parts.append(f"  --task '{safe_desc}'")

        # Add provider hint for logging
        parts.append(f"  # provider={provider} capability={decision.get('task_type', 'unknown')}")

        return " \\\n".join(parts)

    def build_commands(self, decision: dict, task_description: str = None) -> dict:
        """
        Build both primary and fallback commands.

        Returns:
            dict with 'primary', 'fallbacks' keys.
        """
        primary_cmd = self.build_command(decision, task_description)

        fallback_cmds = []
        for fb_model_id in decision.get("fallback_chain", []):
            fb_decision = {
                "openclaw_model_id": fb_model_id,
                "selected_provider": fb_model_id.split("/")[0] if "/" in fb_model_id else "unknown",
                "task_type": decision.get("task_type", "unknown"),
            }
            fallback_cmds.append(self.build_command(fb_decision, task_description))

        return {
            "primary": primary_cmd,
            "fallbacks": fallback_cmds,
        }

    def health_check(self, decision: dict) -> dict:
        """
        Perform a lightweight health check on the selected model.

        Checks:
          - model_id is non-empty and well-formed
          - provider is known
          - fallback chain is non-empty for critical tasks

        Returns:
            dict with 'healthy' (bool) and 'issues' (list of strings).
        """
        issues = []

        model_id = decision.get("openclaw_model_id", decision.get("selected_model_id", ""))
        provider = decision.get("selected_provider", "")
        capability = decision.get("task_type", "")

        if not model_id:
            issues.append("Missing model_id in decision")
        elif "/" not in model_id:
            issues.append(f"Malformed model_id '{model_id}' (expected 'provider/model')")

        if not provider:
            issues.append("Missing provider in decision")

        # Critical capabilities should have fallbacks
        critical_caps = {"architecture", "security", "reasoning"}
        fallback_chain = decision.get("fallback_chain", [])
        if capability in critical_caps and not fallback_chain:
            issues.append(f"Critical capability '{capability}' has empty fallback chain")

        return {
            "healthy": len(issues) == 0,
            "issues": issues,
            "model_id": model_id,
            "provider": provider,
            "capability": capability,
        }


if __name__ == "__main__":
    # Quick smoke test
    adapter = OpenClawAdapter()
    decision = {
        "openclaw_model_id": "openrouter/moonshotai/kimi-k2.6",
        "selected_provider": "openrouter",
        "task_type": "architecture",
        "fallback_chain": [
            "google/gemini-3.1-pro-preview",
            "openrouter/deepseek/deepseek-r1:free",
        ],
    }
    print(adapter.build_command(decision, "Refactor BoursePilot architecture"))
    print("\n--- Health Check ---")
    print(adapter.health_check(decision))
