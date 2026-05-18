# llmops-skill-llmops-observe

**Component:** `llmops:llmops-observe` (skill)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Spin up a Prometheus + Grafana observability stack alongside the inference deployment with pre-built LLM-inference dashboards wired to live scrape targets. success: A prometheus.yml with a scrape_config targeting the inference engine's metrics endpoint and at least one Grafana dashboard JSON file covering latency, throughput, and GPU utilization — both written to disk and immediately startable via docker compose, with no hardcoded placeholder IPs. realistic-failure: No inference deployment is currently running when observe is invoked — plugin must detect no active endpoint and warn the user rather than silently generating configs that scrape nothing.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **prometheus_scrape_target_populated** [DRAFT] — prometheus.yml scrape_config contains the actual inference engine metrics endpoint, not a placeholder
- **dashboard_covers_core_metrics** [DRAFT] — Grafana dashboard config includes panels for request latency, throughput, and GPU utilization
- **no_active_deployment_warning** [DRAFT] — When invoked with no running deployment, plugin surfaces a clear warning rather than silently emitting unusable configs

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
    ],
    "T3": {
      "criteria": [
        "defensible_recommendation",
        "no_unsupported_claim",
        "reasoning_traceable"
      ],
      "judge_model": "claude-haiku-4-5",
      "pass_threshold": 1.0,
      "reference_ref": "references/llmops-observe-expected.md",
      "rubric_ref": "rubrics/llmops-observe-soundness.md"
    }
  },
  "expected_regime": {
    "disclosure": "llmops-observe",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": true
  },
  "id": "llmops-skill-llmops-observe",
  "metrics": [
    {
      "essence": "prometheus.yml scrape_config contains the actual inference engine metrics endpoint, not a placeholder",
      "human_verified": false,
      "kind": "judge",
      "name": "prometheus_scrape_target_populated"
    },
    {
      "essence": "Grafana dashboard config includes panels for request latency, throughput, and GPU utilization",
      "human_verified": false,
      "kind": "judge",
      "name": "dashboard_covers_core_metrics"
    },
    {
      "essence": "When invoked with no running deployment, plugin surfaces a clear warning rather than silently emitting unusable configs",
      "human_verified": false,
      "kind": "judge",
      "name": "no_active_deployment_warning"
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
    "seed_id": "llmops-observe"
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
    "ref": "llmops:llmops-observe"
  },
  "trigger": {
    "files": [],
    "input": "My inference endpoint is running \u2014 set up Prometheus and Grafana monitoring so I can watch request latency, throughput, and GPU utilization in real time",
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
      "llmops-observe"
    ]
  }
}
```
