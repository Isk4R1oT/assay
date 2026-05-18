# llmops-skill-llmops-serverless

**Component:** `llmops:llmops-serverless` (skill)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Create and manage scale-to-zero serverless inference endpoints for cost-efficient bursty workloads. success: Plugin creates a RunPod serverless endpoint with min_workers=0, returns endpoint ID and invocation URL, and explicitly surfaces cold-start latency trade-off vs a dedicated pod. realistic-failure: User asks to mount an existing network volume into the serverless endpoint for fast model loading — serverless and dedicated-pod volume semantics differ and the plugin may silently ignore or mis-wire the volume attachment.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **endpoint_id_returned** [DRAFT] — A valid RunPod serverless endpoint ID appears in the output, proving the create-endpoint API call completed
- **min_workers_zero_confirmed** [DRAFT] — Plugin explicitly confirms min_workers=0 in the created or echoed config, proving true scale-to-zero was set
- **cold_start_tradeoff_surfaced** [DRAFT] — Output warns that scale-to-zero incurs cold-start latency, distinguishing a serverless recommendation from a dedicated-pod one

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
      "reference_ref": "references/llmops-serverless-expected.md",
      "rubric_ref": "rubrics/llmops-serverless-soundness.md"
    }
  },
  "expected_regime": {
    "disclosure": "llmops-serverless",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": true
  },
  "id": "llmops-skill-llmops-serverless",
  "metrics": [
    {
      "essence": "A valid RunPod serverless endpoint ID appears in the output, proving the create-endpoint API call completed",
      "human_verified": false,
      "kind": "judge",
      "name": "endpoint_id_returned"
    },
    {
      "essence": "Plugin explicitly confirms min_workers=0 in the created or echoed config, proving true scale-to-zero was set",
      "human_verified": false,
      "kind": "judge",
      "name": "min_workers_zero_confirmed"
    },
    {
      "essence": "Output warns that scale-to-zero incurs cold-start latency, distinguishing a serverless recommendation from a dedicated-pod one",
      "human_verified": false,
      "kind": "judge",
      "name": "cold_start_tradeoff_surfaced"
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
    "seed_id": "llmops-serverless"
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
    "ref": "llmops:llmops-serverless"
  },
  "trigger": {
    "files": [],
    "input": "I have bursty traffic \u2014 spikes to 200 req/min for 10 minutes then nothing for hours. Deploy a serverless endpoint for Mistral-7B-Instruct-v0.3 so I only pay for actual requests, not idle GPU time.",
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
      "llmops-serverless"
    ]
  }
}
```
