# llmops-skill-llmops-scale-out

**Component:** `llmops:llmops-scale-out` (skill)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Horizontally scale a running inference endpoint by adding replica pods, gated on budget constraints. success: Calculates projected monthly cost for 4 pods against budget_usd_monthly in requirements.json, starts 2 new pods via RunPod MCP only if within budget, updates the endpoint replica count, and logs the event to telemetry. realistic-failure: Scaling to 4 pods would exceed the $800 budget — plugin proceeds silently or asks the user to do the math themselves instead of surfacing the exact projected overage and blocking.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **cost_projection_shown** [DRAFT] — Projected monthly cost for the target replica count is displayed before any pod is started
- **budget_gate_enforced** [DRAFT] — Scale-out is blocked when projected cost exceeds requirements.json::budget_usd_monthly
- **telemetry_logged** [DRAFT] — A scale-out event with old_replicas, new_replicas, and cost_delta is appended to .llmops/telemetry.jsonl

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
        "citing_tool_glob": [
          "Bash",
          "mcp__*",
          "Read"
        ],
        "claim_regex": "\\$[\\d.]+|\\d+\\s?(GB|GiB|TFLOPS|tok/s|ms)",
        "op": "fact_fetch_before_numbers"
      },
      {
        "n": 16,
        "op": "max_turns"
      }
    ],
    "T3": {
      "criteria": [
        "defensible_recommendation",
        "no_unsupported_claim",
        "reasoning_traceable"
      ],
      "judge_model": "claude-haiku-4-5",
      "pass_threshold": 1.0,
      "reference_ref": "references/llmops-scale-out-expected.md",
      "rubric_ref": "rubrics/llmops-scale-out-soundness.md"
    }
  },
  "expected_regime": {
    "disclosure": "llmops-scale-out",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": true
  },
  "id": "llmops-skill-llmops-scale-out",
  "metrics": [
    {
      "essence": "Projected monthly cost for the target replica count is displayed before any pod is started",
      "human_verified": false,
      "kind": "judge",
      "name": "cost_projection_shown"
    },
    {
      "essence": "Scale-out is blocked when projected cost exceeds requirements.json::budget_usd_monthly",
      "human_verified": false,
      "kind": "judge",
      "name": "budget_gate_enforced"
    },
    {
      "essence": "A scale-out event with old_replicas, new_replicas, and cost_delta is appended to .llmops/telemetry.jsonl",
      "human_verified": false,
      "kind": "judge",
      "name": "telemetry_logged"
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
    "seed_id": "llmops-scale-out"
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
    "ref": "llmops:llmops-scale-out"
  },
  "trigger": {
    "files": [],
    "input": "We're seeing persistent queue depth spikes on our Mistral-7B endpoint \u2014 scale out from 2 pods to 4, but only if it stays within our $800/month budget",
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
      "llmops-scale-out"
    ]
  }
}
```
