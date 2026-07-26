# OpenClaw Development Model Router — Architecture v2.0

## Overview

The v2.0 router transforms a static complexity-based model selector into a **provider-aware LLM orchestration layer**. It routes development tasks to the most appropriate model based on task capability, cost tier, and fallback availability.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                     User Request                                 │
└──────────────────────────┬────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│  Classifier                                                      │
│  ├── Keyword scoring (primary=2×, secondary=1×)                 │
│  ├── Capability detection (7 categories)                        │
│  ├── Operation detection (create/modify/delete/review/query)    │
│  └── Complexity estimation (simple/medium/large/expert)           │
└──────────────────────────┬────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│  Router                                                          │
│  ├── v1.5 backward-compat: complexity → model name              │
│  └── v2.0 capability routing:                                  │
│      ├─ Load routing_policy for detected capability              │
│      ├─ Resolve primary {provider, model}                        │
│      ├─ Resolve fallback chain                                 │
│      └─ Build output with provider + model_id fields             │
└──────────────────────────┬────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│  Model Registry (models_config.json)                             │
│  ├── Providers: Google, OpenRouter                               │
│  ├── Models: real OpenClaw identifiers                           │
│  │   ├─ google/gemini-3.1-flash-lite                            │
│   │   ├─ google/gemini-3.1-pro-preview                           │
│   │   ├─ openrouter/moonshotai/kimi-k2.6                         │
│   │   ├─ openrouter/qwen/qwen-2.5-coder-32b-instruct:free        │
│   │   ├─ openrouter/deepseek/deepseek-r1:free                    │
│   │   └─ openrouter/mistralai/mistral-small-3.1-24b-instruct:free│
│  ├── Routing Policy: capability → primary + fallback               │
│  └── Backward Compatibility: complexity → legacy names           │
└──────────────────────────┬────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│  Provider Adapter (openclaw_adapter.py)                          │
│  ├── Build executable openclaw CLI commands                      │
│  ├── Health check (model_id, provider, fallback chain)           │
│  └── Fallback command generation                                 │
└──────────────────────────┬────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│  OpenClaw Agent                                                  │
│  └── Executes with --agent boursepilot-dev --model <model_id>   │
└─────────────────────────────────────────────────────────────────┘
```

## Capability Routing Matrix

| Capability    | Primary Model                              | Fallback Chain                                         | Cost     |
|---------------|-------------------------------------------|--------------------------------------------------------|----------|
| documentation | google/gemini-3.1-flash-lite              | openrouter/mistral-small-free → google/gemini-2.5-flash-lite | low      |
| coding        | openrouter/qwen-2.5-coder-32b-instruct:free | google/gemini-3.1-flash-lite → openrouter/kimi-k2.6  | free     |
| debugging     | openrouter/qwen-2.5-coder-32b-instruct:free | openrouter/kimi-k2.6 → google/gemini-3.1-flash-lite  | free     |
| architecture  | openrouter/moonshotai/kimi-k2.6           | google/gemini-3.1-pro-preview → openrouter/deepseek-r1:free | high     |
| reasoning     | openrouter/deepseek/deepseek-r1:free      | google/gemini-3.1-pro-preview → openrouter/kimi-k2.6   | free     |
| security      | openrouter/moonshotai/kimi-k2.6           | google/gemini-3.1-pro-preview → openrouter/deepseek-r1:free | high     |
| research      | openrouter/deepseek/deepseek-r1:free      | google/gemini-3.1-pro-preview → openrouter/kimi-k2.6   | free     |

## Output Schema

```json
{
  "timestamp": "2026-07-26T12:17:47.851004+00:00",
  "task_type": "architecture",
  "operation": "modify",
  "complexity": "expert",
  "risk_level": "high",
  "selected_provider": "openrouter",
  "selected_model_id": "openrouter/moonshotai/kimi-k2.6",
  "openclaw_model_id": "openrouter/moonshotai/kimi-k2.6",
  "selected_model_name": "OpenRouter Kimi",
  "cost_level": "high",
  "confidence": 0.92,
  "fallback_chain": [
    "google/gemini-3.1-pro-preview",
    "openrouter/deepseek/deepseek-r1:free"
  ],
  "fallback_providers": [...],
  "reason": ["Capability 'architecture' routed to openrouter/kimi-k2.6 ..."],
  "selected_model": "OpenRouter Kimi",
  "fallback_model": "Gemini Pro"
}
```

## Adding a New Model

1. Edit `models_config.json`:
   ```json
   "providers": {
     "<provider>": {
       "models": {
         "<model-key>": {
           "model_id": "<openclaw-model-id>",
           "name": "<human-readable-name>",
           "capabilities": ["coding", "debugging"],
           "cost_level": "free",
           "priority": 2,
           "tier": "free"
         }
       }
     }
   }
   ```

2. Update routing policy (if this model should be primary/fallback for any capability):
   ```json
   "routing_policy": {
     "coding": {
       "primary": { "provider": "<provider>", "model": "<model-key>" },
       "fallback": [...]
     }
   }
   ```

3. Run tests: `python3 -m unittest tests_router.py -v`

## Health Check

The `openclaw_adapter.py` performs pre-flight validation:

- **model_id** is non-empty and well-formed (`provider/model`)
- **provider** is specified
- **fallback chain** is non-empty for critical capabilities (architecture, security, reasoning)

## Backward Compatibility

v1.5 tests remain valid because the router preserves:
- `selected_model` — human-friendly name from backward_compat mapping
- `complexity` — derived from capability-to-complexity mapping
- `cost_level` — from backward_compat model entry
- `fallback_model` — next lower complexity model

New v2.0 fields are additive and do not break existing consumers.
