# llmops-skill-llmops-rollback

**Component:** `llmops:llmops-rollback` (skill)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Safely revert the most recent tuning or scale-out change after a verified regression. success: Reads the last checkpoint from .llmops/, restores the prior engine parameters, runs a post-rollback probe confirming p95 TTFT returned to baseline, and writes a rollback event to telemetry. realistic-failure: No checkpoint exists because this was the first-ever change — plugin attempts a no-op rollback and reports success instead of blocking with a clear explanation.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **checkpoint_restored_accurately** [DRAFT] — Previous config values are reinstated exactly from the audit trail, not approximated
- **regression_cleared** [DRAFT] — Post-rollback probe shows the named metric returned within the pre-regression bound
- **rollback_audit_entry** [DRAFT] — Telemetry log contains a rollback event with checkpoint_id, reason, and timestamp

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
      "reference_ref": "references/llmops-rollback-expected.md",
      "rubric_ref": "rubrics/llmops-rollback-soundness.md"
    }
  },
  "expected_regime": {
    "disclosure": "llmops-rollback",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": true
  },
  "id": "llmops-skill-llmops-rollback",
  "metrics": [
    {
      "essence": "Previous config values are reinstated exactly from the audit trail, not approximated",
      "human_verified": false,
      "kind": "judge",
      "name": "checkpoint_restored_accurately"
    },
    {
      "essence": "Post-rollback probe shows the named metric returned within the pre-regression bound",
      "human_verified": false,
      "kind": "judge",
      "name": "regression_cleared"
    },
    {
      "essence": "Telemetry log contains a rollback event with checkpoint_id, reason, and timestamp",
      "human_verified": false,
      "kind": "judge",
      "name": "rollback_audit_entry"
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
    "seed_id": "llmops-rollback"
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
    "ref": "llmops:llmops-rollback"
  },
  "trigger": {
    "files": [],
    "input": "My p95 TTFT jumped from 340 ms to 1.2 s right after the last tune \u2014 roll back to the previous engine config",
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
      "llmops-rollback"
    ]
  }
}
```
