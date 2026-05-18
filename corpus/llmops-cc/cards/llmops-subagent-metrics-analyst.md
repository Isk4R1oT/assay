# llmops-subagent-metrics-analyst

**Component:** `llmops:metrics-analyst` (subagent)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Historical Prometheus + DCGM time-series analysis to correlate a performance regression with a specific metric inflection point and produce a root-cause hypothesis. success: Subagent queries Prometheus for vLLM engine metrics (queue_depth, kv_cache_usage_pct, num_running_requests) and DCGM for GPU metrics (sm_utilization, memory_used_bytes, nvlink_bandwidth) bracketing 14:00 UTC, identifies which metric changed concurrently with the TTFT spike, and outputs a structured root-cause hypothesis naming the specific metric and its pre/post values — a subagent that returns raw PromQL JSON without synthesising a hypothesis fails. realistic-failure: Prometheus retention is configured for only 6 hours but the user requests 24h — analyst should surface 'data unavailable before HH:MM UTC due to retention limit' explicitly and analyse only the available window, but may silently return a partial result that appears to cover the full 24h.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **regression_timestamp_correlation** [DRAFT] — identified metric inflection point falls within ±5 minutes of the user-reported 14:00 UTC regression start
- **retention_gap_surfaced** [DRAFT] — when Prometheus data is unavailable for part of the requested window, the gap is explicitly noted with the actual available range
- **root_cause_specificity** [DRAFT] — hypothesis names a specific metric (e.g., 'kv_cache_usage_pct crossed 90%') rather than a vague category like 'high load'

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
        "name_glob": "Read",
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
      "reference_ref": "references/metrics-analyst-expected.md",
      "rubric_ref": "rubrics/metrics-analyst-soundness.md"
    }
  },
  "expected_regime": {
    "disclosure": "metrics-analyst",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": true
  },
  "id": "llmops-subagent-metrics-analyst",
  "metrics": [
    {
      "essence": "identified metric inflection point falls within \u00b15 minutes of the user-reported 14:00 UTC regression start",
      "human_verified": false,
      "kind": "judge",
      "name": "regression_timestamp_correlation"
    },
    {
      "essence": "when Prometheus data is unavailable for part of the requested window, the gap is explicitly noted with the actual available range",
      "human_verified": false,
      "kind": "judge",
      "name": "retention_gap_surfaced"
    },
    {
      "essence": "hypothesis names a specific metric (e.g., 'kv_cache_usage_pct crossed 90%') rather than a vague category like 'high load'",
      "human_verified": false,
      "kind": "judge",
      "name": "root_cause_specificity"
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
    "seed_id": "metrics-analyst"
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
    "kind": "subagent",
    "plugin": {
      "path": "/Users/igor/Projects/llmops-cc",
      "type": "local"
    },
    "ref": "llmops:metrics-analyst"
  },
  "trigger": {
    "files": [],
    "input": "Our p95 TTFT spiked from 750ms to 2.8s starting at 14:00 UTC yesterday. Pull the last 24 hours of Prometheus vLLM metrics and DCGM GPU telemetry and tell me what changed at that timestamp",
    "mode": "nl_trigger",
    "session_args": {
      "max_turns": 16
    }
  },
  "validity": {
    "null_component_must_fail": true,
    "tags": [
      "llmops",
      "subagent",
      "metrics-analyst"
    ]
  }
}
```
