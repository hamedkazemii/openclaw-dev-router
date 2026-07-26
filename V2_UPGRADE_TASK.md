
# OpenClaw Development Model Router v2.0

Upgrade router from static classifier to real OpenClaw model selector.

Requirements:

1. Inspect current:
- router.py
- classifier.py
- models_config.json
- tests_router.py

2. Redesign models_config.json:

Every model must contain:

- provider
- OpenClaw model id
- cost level
- capability tags
- priority
- fallback priority


Example:

{
 "provider":"openrouter",
 "model":"moonshotai/kimi-k2.6"
}


3. Add model capability registry:

Categories:

- documentation
- coding
- debugging
- architecture
- reasoning
- security
- research


4. Add OpenRouter free model support.

Create configuration layer that supports:

- free models
- cheap models
- premium models


5. Preserve Google Gemini native provider:

google/gemini-3.1-flash-lite

must remain available.


6. Router output schema must become:

{
 timestamp,
 task_type,
 complexity,
 risk_level,
 selected_provider,
 selected_model,
 openclaw_model_id,
 fallback_chain,
 confidence,
 reason
}


7. Add OpenClaw execution adapter.

Create:

openclaw_adapter.py


It must generate:

openclaw agent \
 --agent boursepilot-dev \
 --model PROVIDER/MODEL


8. Add tests:

Test routing:

- README edit
- Python bug fix
- Telegram debugging
- Architecture design
- Security review


9. Add model health check:

Before selecting a model verify:

- provider configured
- api key exists
- model available


10. Update documentation:

Create:

ARCHITECTURE_V2.md


Explain:

Classifier
    |
Router
    |
Model Registry
    |
Provider Adapter
    |
OpenClaw Agent


Do not modify BoursePilot project.

Only modify:

/root/projects/openclaw-dev-router


After completion:

Run:

python3 -m unittest tests_router.py -v


Return:

- files changed
- architecture summary
- test results

