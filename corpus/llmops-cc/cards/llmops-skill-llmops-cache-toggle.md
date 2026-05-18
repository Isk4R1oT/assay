# llmops-skill-llmops-cache-toggle

**Component:** `llmops:llmops-cache-toggle` (skill)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Toggle prefix caching off (or on) with a pre-commit TTFT impact prediction and correct handling of vLLM V1's silently-ignored --enable-prefix-caching flag. success: Output includes the predicted TTFT delta from llmops_calc, shows the exact config flag change applied, and — critically — uses --no-enable-prefix-caching rather than --enable-prefix-caching when vLLM ≥0.6.0 (V1) is detected. realistic-failure: Engine is vLLM V1 (≥0.6.0) and plugin emits --enable-prefix-caching as though it will take effect — the flag is silently ignored by V1 so caching remains on and the benchmark is invalidated.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **v1_version_detection** [DRAFT] — Plugin detects vLLM V1 and selects --no-enable-prefix-caching instead of --enable-prefix-caching
- **ttft_prediction_present** [DRAFT] — Output includes a numeric TTFT impact estimate from llmops_calc before the config change is applied
- **engine_config_mutated** [DRAFT] — Running engine's effective config reflects the toggled state after the operation completes

_Agent PROPOSES metrics; each is tiered by code — kind:judge ⇒ DRAFT, never auto-upgraded. To make one CREDIBLE-eligible, a human edits the json block (kind:deterministic / human_verified:true)._

_Edit this prose and the plain fields below freely; `assay review` reads this file; the JSONL is DERIVED from the json block. The scored oracle is deterministic / the plugin's own checker — never the drafter's asserted answer._

## case (machine block — the compiler reads ONLY this)

```json
{
  "assertions": {
    "T1": [
      {
        "equals": "success",
        "op": "result_subtype"
      }
    ],
    "T2": [
      {
        "name_glob": "Bash",
        "op": "tool_called"
      },
      {
        "name_glob": "WebFetch",
        "op": "tool_not_called"
      },
      {
        "n": 16,
        "op": "max_turns"
      }
    ]
  },
  "expected_regime": {
    "disclosure": "llmops-cache-toggle",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": true
  },
  "id": "llmops-skill-llmops-cache-toggle",
  "metrics": [
    {
      "essence": "Plugin detects vLLM V1 and selects --no-enable-prefix-caching instead of --enable-prefix-caching",
      "human_verified": false,
      "kind": "judge",
      "name": "v1_version_detection"
    },
    {
      "essence": "Output includes a numeric TTFT impact estimate from llmops_calc before the config change is applied",
      "human_verified": false,
      "kind": "judge",
      "name": "ttft_prediction_present"
    },
    {
      "essence": "Running engine's effective config reflects the toggled state after the operation completes",
      "human_verified": false,
      "kind": "judge",
      "name": "engine_config_mutated"
    }
  ],
  "mocks": [
    {
      "is_error": false,
      "match": {},
      "match_id": "context7",
      "response": {
        "content": [
          {
            "text": "{\"_assay\":\"mock context7 \u2014 no oracle\"}",
            "type": "text"
          }
        ]
      },
      "tool": "mcp__context7__*"
    },
    {
      "is_error": false,
      "match": {},
      "match_id": "huggingface",
      "response": {
        "content": [
          {
            "text": "{\"_assay\":\"mock huggingface \u2014 no oracle\"}",
            "type": "text"
          }
        ]
      },
      "tool": "mcp__huggingface__*"
    },
    {
      "is_error": false,
      "match": {},
      "match_id": "runpod",
      "response": {
        "content": [
          {
            "text": "{\"_assay\":\"mock runpod \u2014 no oracle\"}",
            "type": "text"
          }
        ]
      },
      "tool": "mcp__runpod__*"
    },
    {
      "is_error": false,
      "match": {},
      "match_id": "runpod-docs",
      "response": {
        "content": [
          {
            "text": "{\"_assay\":\"mock runpod-docs \u2014 no oracle\"}",
            "type": "text"
          }
        ]
      },
      "tool": "mcp__runpod-docs__*"
    },
    {
      "is_error": false,
      "match": {
        "command_regex": "curl |wget |https?://"
      },
      "match_id": "net",
      "noop_input": {
        "command": "true"
      },
      "response": {
        "exit": 0,
        "stderr": "",
        "stdout": ""
      },
      "tool": "Bash"
    },
    {
      "is_error": false,
      "match": {},
      "match_id": "wf",
      "response": {
        "content": [
          {
            "text": "ASSAY: network disabled",
            "type": "text"
          }
        ]
      },
      "tool": "WebFetch"
    }
  ],
  "provenance": {
    "generator_model": "claude-sonnet-4-6",
    "human_verified_oracle": false,
    "origin": "generator_expanded",
    "seed_id": "llmops-cache-toggle"
  },
  "runtime": {
    "max_budget_usd": 0.8,
    "model": "claude-opus-4-7"
  },
  "stats": {
    "expect": {
      "max_ci_halfwidth": 0.4,
      "pass_caret_k_min": 0.5
    },
    "repeats": 5
  },
  "target": {
    "kind": "skill",
    "plugin": {
      "path": "/Users/igor/Projects/llmops-cc",
      "type": "local"
    },
    "ref": "llmops:llmops-cache-toggle"
  },
  "trigger": {
    "files": [],
    "input": "Disable prefix caching on the running engine so I can run a clean cold-cache A/B benchmark",
    "mode": "nl_trigger",
    "session_args": {
      "max_turns": 16
    }
  },
  "validity": {
    "null_component_must_fail": true,
    "tags": [
      "llmops",
      "skill",
      "llmops-cache-toggle"
    ]
  }
}
```
