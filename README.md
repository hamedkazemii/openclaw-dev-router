# OpenClaw Development Model Router v2.0

A provider-aware LLM orchestration layer that routes development tasks to the most appropriate model based on task capability, cost, and availability.

## Quick Start

```bash
cd /root/projects/openclaw-dev-router
python3 -m unittest tests_router.py -v
```

## Architecture

```
Classifier → Router → Model Registry → Provider Adapter → OpenClaw Agent
```

- **Classifier** (`classifier.py`): Keyword-scoring classifier with 7 capability categories
- **Router** (`router.py`): Capability-based routing with v1.5 backward compatibility
- **Model Registry** (`models_config.json`): Provider-aware model definitions with real OpenClaw IDs
- **Provider Adapter** (`openclaw_adapter.py`): Generates executable `openclaw agent` commands

## Capabilities

| Capability   | Description                          | Primary Model                                |
|--------------|--------------------------------------|---------------------------------------------|
| documentation| README, docs, comments               | google/gemini-3.1-flash-lite                |
| coding       | Bug fix, Python changes             | openrouter/qwen-2.5-coder-32b-instruct:free |
| debugging    | Errors, logs, stack traces           | openrouter/qwen-2.5-coder-32b-instruct:free |
| architecture | System design, major refactoring    | openrouter/moonshotai/kimi-k2.6             |
| reasoning    | Analysis, comparison, trade-offs     | openrouter/deepseek/deepseek-r1:free        |
| security     | Security review, audit               | openrouter/moonshotai/kimi-k2.6             |
| research     | Investigation, benchmarking         | openrouter/deepseek/deepseek-r1:free        |

## Provider Models

### Google
- `google/gemini-3.1-flash-lite` — free, fast, documentation/coding/debugging
- `google/gemini-3.1-pro-preview` — premium, architecture/reasoning/research/security
- `google/gemini-2.5-flash-lite` — free fallback for medium complexity

### OpenRouter
- `openrouter/moonshotai/kimi-k2.6` — premium, high-capability generalist
- `openrouter/qwen/qwen-2.5-coder-32b-instruct:free` — free coding/debugging
- `openrouter/deepseek/deepseek-r1:free` — free reasoning/research
- `openrouter/mistralai/mistral-small-3.1-24b-instruct:2503:free` — free general fallback

## Router Output

```python
{
    "timestamp": "...",
    "task_type": "architecture",
    "operation": "modify",
    "complexity": "expert",
    "risk_level": "high",
    "selected_provider": "openrouter",
    "selected_model_id": "openrouter/moonshotai/kimi-k2.6",
    "openclaw_model_id": "openrouter/moonshotai/kimi-k2.6",
    "cost_level": "high",
    "confidence": 0.92,
    "fallback_chain": ["google/gemini-3.1-pro-preview", "..."],
    "reason": ["..."],
    # v1.5 backward-compatible fields
    "selected_model": "OpenRouter Kimi",
    "fallback_model": "Gemini Pro",
}
```

## OpenClaw Adapter

```python
from router import ModelRouter
from openclaw_adapter import OpenClawAdapter

router = ModelRouter()
adapter = OpenClawAdapter(agent="boursepilot-dev")

decision = router.route("Refactor BoursePilot architecture")
cmd = adapter.build_command(decision)
# openclaw agent \
#   --agent boursepilot-dev \
#   --model openrouter/moonshotai/kimi-k2.6 \
#   # provider=openrouter capability=architecture

health = adapter.health_check(decision)
# {"healthy": true, "issues": [], ...}
```

## Adding a New Model

1. Add the model entry to `models_config.json` under the appropriate provider.
2. Update `routing_policy` if the model should be primary/fallback for any capability.
3. Run `python3 -m unittest tests_router.py -v` to verify.

See [ARCHITECTURE_V2.md](ARCHITECTURE_V2.md) for the full architecture specification.
