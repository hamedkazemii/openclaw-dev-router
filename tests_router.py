import unittest
from router import ModelRouter
from openclaw_adapter import OpenClawAdapter


class TestRouterV1BackwardCompat(unittest.TestCase):
    """v1.5 backward-compatibility tests — these MUST continue to pass."""

    def setUp(self):
        self.router = ModelRouter()

    def test_fix_typo(self):
        result = self.router.route("Fix typo in README")
        self.assertEqual(result["selected_model"], "Gemini 3.1 Flash Lite")
        self.assertEqual(result["complexity"], "simple")
        self.assertEqual(result["risk_level"], "low")
        self.assertEqual(result["cost_level"], "low")
        self.assertIsInstance(result["confidence"], float)

    def test_debug_telegram(self):
        result = self.router.route("Debug Telegram callback issue")
        self.assertEqual(result["selected_model"], "Gemini 2.5 Flash Lite")
        self.assertEqual(result["complexity"], "medium")

    def test_refactor_portfolio(self):
        result = self.router.route("Refactor Portfolio architecture")
        self.assertEqual(result["selected_model"], "OpenRouter Kimi")
        self.assertEqual(result["complexity"], "large")

    def test_design_architecture(self):
        result = self.router.route("Design autonomous AI development architecture")
        self.assertEqual(result["selected_model"], "Gemini Pro")
        self.assertEqual(result["complexity"], "expert")

    def test_update_readme(self):
        result = self.router.route("Update README documentation")
        self.assertEqual(result["selected_model"], "Gemini 3.1 Flash Lite")
        self.assertNotIn(result["selected_model"], ["OpenRouter Kimi", "Gemini Pro"])


class TestRouterV2ProviderAware(unittest.TestCase):
    """v2.0 provider-aware routing tests."""

    def setUp(self):
        self.router = ModelRouter()

    # --- Capability routing: documentation ---
    def test_readme_edit_v2(self):
        result = self.router.route("Fix typo in README")
        self.assertEqual(result["selected_provider"], "google")
        self.assertEqual(result["selected_model_id"], "google/gemini-3.1-flash-lite")
        self.assertEqual(result["openclaw_model_id"], "google/gemini-3.1-flash-lite")
        self.assertEqual(result["task_type"], "documentation")
        self.assertIn("openrouter/mistralai/mistral-small-3.1-24b-instruct-2503:free",
                      result["fallback_chain"])

    def test_update_docs_v2(self):
        result = self.router.route("Update README documentation")
        self.assertEqual(result["selected_provider"], "google")
        self.assertEqual(result["selected_model_id"], "google/gemini-3.1-flash-lite")

    # --- Capability routing: coding ---
    def test_python_bug_fix_v2(self):
        result = self.router.route("Fix Telegram authentication bug")
        self.assertEqual(result["task_type"], "coding")
        self.assertEqual(result["selected_provider"], "openrouter")
        self.assertEqual(result["selected_model_id"],
                         "openrouter/qwen/qwen-2.5-coder-32b-instruct:free")
        self.assertIn("google/gemini-3.1-flash-lite", result["fallback_chain"])

    def test_add_feature_v2(self):
        result = self.router.route("Add new Python feature")
        self.assertEqual(result["task_type"], "coding")
        self.assertEqual(result["selected_provider"], "openrouter")

    # --- Capability routing: debugging ---
    def test_debug_error_v2(self):
        result = self.router.route("Debug error in login module")
        self.assertEqual(result["task_type"], "debugging")
        self.assertEqual(result["selected_provider"], "openrouter")
        self.assertEqual(result["selected_model_id"],
                         "openrouter/qwen/qwen-2.5-coder-32b-instruct:free")
        self.assertIn("openrouter/moonshotai/kimi-k2.6", result["fallback_chain"])

    def test_stack_trace_v2(self):
        result = self.router.route("Analyze stack trace from production")
        self.assertEqual(result["task_type"], "debugging")
        self.assertEqual(result["selected_provider"], "openrouter")

    # --- Capability routing: architecture ---
    def test_refactor_architecture_v2(self):
        result = self.router.route("Refactor BoursePilot architecture")
        self.assertEqual(result["task_type"], "architecture")
        self.assertEqual(result["selected_provider"], "openrouter")
        self.assertEqual(result["selected_model_id"], "openrouter/moonshotai/kimi-k2.6")
        self.assertIn("google/gemini-3.1-pro-preview", result["fallback_chain"])

    def test_system_design_v2(self):
        result = self.router.route("Design autonomous AI system")
        self.assertEqual(result["task_type"], "architecture")
        self.assertIn(result["selected_model_id"],
                      ["openrouter/moonshotai/kimi-k2.6", "google/gemini-3.1-pro-preview"])

    # --- Capability routing: reasoning / research ---
    def test_reasoning_task_v2(self):
        result = self.router.route("Evaluate trade-offs between microservices and monolith")
        self.assertEqual(result["task_type"], "reasoning")
        self.assertEqual(result["selected_provider"], "openrouter")
        self.assertEqual(result["selected_model_id"], "openrouter/deepseek/deepseek-r1:free")

    def test_research_task_v2(self):
        result = self.router.route("Research best practices for async Python")
        self.assertEqual(result["task_type"], "research")
        self.assertEqual(result["selected_provider"], "openrouter")
        self.assertEqual(result["selected_model_id"], "openrouter/deepseek/deepseek-r1:free")

    # --- Capability routing: security ---
    def test_security_review_v2(self):
        result = self.router.route("Security review for authentication flow")
        self.assertEqual(result["task_type"], "security")
        self.assertEqual(result["selected_provider"], "openrouter")
        self.assertEqual(result["selected_model_id"], "openrouter/moonshotai/kimi-k2.6")
        self.assertIn("google/gemini-3.1-pro-preview", result["fallback_chain"])

    # --- Schema completeness ---
    def test_output_schema_completeness(self):
        result = self.router.route("Any test request")
        required_v2_fields = [
            "timestamp", "task_type", "operation", "complexity",
            "risk_level", "selected_provider", "selected_model_id",
            "openclaw_model_id", "cost_level", "confidence",
            "fallback_chain", "reason",
            # v1.5 backward-compat
            "selected_model", "fallback_model",
        ]
        for field in required_v2_fields:
            self.assertIn(field, result, f"Missing required field: {field}")


class TestOpenClawAdapter(unittest.TestCase):
    """Tests for the OpenClaw execution adapter."""

    def setUp(self):
        self.adapter = OpenClawAdapter(agent="boursepilot-dev")

    def test_build_command_basic(self):
        decision = {
            "openclaw_model_id": "openrouter/moonshotai/kimi-k2.6",
            "selected_provider": "openrouter",
            "task_type": "architecture",
        }
        cmd = self.adapter.build_command(decision)
        self.assertIn("openclaw agent", cmd)
        self.assertIn("--agent boursepilot-dev", cmd)
        self.assertIn("--model openrouter/moonshotai/kimi-k2.6", cmd)

    def test_build_command_with_task(self):
        decision = {
            "openclaw_model_id": "google/gemini-3.1-flash-lite",
            "selected_provider": "google",
            "task_type": "documentation",
        }
        cmd = self.adapter.build_command(decision, "Fix typo in README")
        self.assertIn("--task", cmd)
        self.assertIn("Fix typo in README", cmd)

    def test_build_commands_with_fallbacks(self):
        decision = {
            "openclaw_model_id": "openrouter/moonshotai/kimi-k2.6",
            "selected_provider": "openrouter",
            "task_type": "architecture",
            "fallback_chain": [
                "google/gemini-3.1-pro-preview",
                "openrouter/deepseek/deepseek-r1:free",
            ],
        }
        commands = self.adapter.build_commands(decision, "Refactor architecture")
        self.assertIn("primary", commands)
        self.assertEqual(len(commands["fallbacks"]), 2)
        self.assertIn("google/gemini-3.1-pro-preview", commands["fallbacks"][0])

    def test_health_check_healthy(self):
        decision = {
            "openclaw_model_id": "openrouter/moonshotai/kimi-k2.6",
            "selected_provider": "openrouter",
            "task_type": "architecture",
            "fallback_chain": ["google/gemini-3.1-pro-preview"],
        }
        health = self.adapter.health_check(decision)
        self.assertTrue(health["healthy"])
        self.assertEqual(len(health["issues"]), 0)

    def test_health_check_missing_model(self):
        decision = {
            "selected_provider": "openrouter",
            "task_type": "coding",
        }
        health = self.adapter.health_check(decision)
        self.assertFalse(health["healthy"])
        self.assertTrue(any("Missing model_id" in i for i in health["issues"]))

    def test_health_check_critical_no_fallback(self):
        decision = {
            "openclaw_model_id": "openrouter/moonshotai/kimi-k2.6",
            "selected_provider": "openrouter",
            "task_type": "architecture",
            "fallback_chain": [],
        }
        health = self.adapter.health_check(decision)
        self.assertFalse(health["healthy"])
        self.assertTrue(any("empty fallback chain" in i for i in health["issues"]))


if __name__ == '__main__':
    unittest.main()
