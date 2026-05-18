# llmops-skill-llmops-billing

**Component:** `llmops:llmops-billing` (skill)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Surface RunPod MTD spend cross-referenced against requirements.json budget to catch overruns before they compound. success: Markdown report containing current balance, MTD spend by pod, projected monthly burn, % of budget consumed, and a recommendation when trending over — all sourced from live RunPod API not cached state. realistic-failure: requirements.json has no budget_usd_monthly field — cross-reference comparison silently produces a vacuous report that claims 0% consumed.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **report_section_completeness** [DRAFT] — All five required sections (balance, MTD spend, projected burn, % budget, recommendation) are present in output
- **overrun_flag_accuracy** [DRAFT] — Recommendation correctly fires when projected monthly spend exceeds declared budget_usd_monthly
- **spend_source_fidelity** [DRAFT] — Figures derive from live RunPod API call, not stale telemetry.jsonl totals, when both are available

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
      "reference_ref": "references/llmops-billing-expected.md",
      "rubric_ref": "rubrics/llmops-billing-soundness.md"
    }
  },
  "expected_regime": {
    "disclosure": "llmops-billing",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": true
  },
  "id": "llmops-skill-llmops-billing",
  "metrics": [
    {
      "essence": "All five required sections (balance, MTD spend, projected burn, % budget, recommendation) are present in output",
      "human_verified": false,
      "kind": "judge",
      "name": "report_section_completeness"
    },
    {
      "essence": "Recommendation correctly fires when projected monthly spend exceeds declared budget_usd_monthly",
      "human_verified": false,
      "kind": "judge",
      "name": "overrun_flag_accuracy"
    },
    {
      "essence": "Figures derive from live RunPod API call, not stale telemetry.jsonl totals, when both are available",
      "human_verified": false,
      "kind": "judge",
      "name": "spend_source_fidelity"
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
    "seed_id": "llmops-billing"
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
    "ref": "llmops:llmops-billing"
  },
  "trigger": {
    "files": [],
    "input": "How much have we spent this month and are we on track against our $500 monthly budget?",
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
      "llmops-billing"
    ]
  }
}
```
