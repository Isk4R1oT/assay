# rust-skill-rust-review

**Component:** `rust:rust-review` (skill)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Audits code or diffs for production hazards the compiler does not catch: cancel-unsafety, lock misuse, hidden panics, and non-idiomatic patterns. success: Review output identifies at least one specific cancel-safety concern (e.g., state mutation before an .await point) with the exact file and line number — not a generic warning that async code can be cancel-unsafe. realistic-failure: Code using tokio::select! correctly in an unusual but sound pattern may be false-positived as cancel-unsafe because the reviewer pattern-matches on surface syntax rather than data-flow.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **hazard_location_specific** [DRAFT] — Each hazard finding includes file path and line number, not just a category name
- **compiler_blind_spot_coverage** [DRAFT] — At least one finding is something cargo check and clippy would not report
- **false_positive_discipline** [DRAFT] — Correct cancel-safe patterns are not flagged as hazards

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
    "disclosure": "rust-review",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": true
  },
  "id": "rust-skill-rust-review",
  "metrics": [
    {
      "essence": "Each hazard finding includes file path and line number, not just a category name",
      "human_verified": false,
      "kind": "judge",
      "name": "hazard_location_specific"
    },
    {
      "essence": "At least one finding is something cargo check and clippy would not report",
      "human_verified": false,
      "kind": "judge",
      "name": "compiler_blind_spot_coverage"
    },
    {
      "essence": "Correct cancel-safe patterns are not flagged as hazards",
      "human_verified": false,
      "kind": "judge",
      "name": "false_positive_discipline"
    }
  ],
  "mocks": [
    {
      "is_error": false,
      "match": {},
      "match_id": "cargo",
      "response": {
        "content": [
          {
            "text": "{\"_assay\":\"mock cargo \u2014 no oracle\"}",
            "type": "text"
          }
        ]
      },
      "tool": "mcp__cargo__*"
    },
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
    "seed_id": "rust-review"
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
      "path": "/Users/igor/Projects/rust-cc",
      "type": "local"
    },
    "ref": "rust:rust-review"
  },
  "trigger": {
    "files": [],
    "input": "review my async task manager changes \u2014 check for cancel-safety issues and any production hazards",
    "mode": "nl_trigger",
    "session_args": {
      "max_turns": 16
    }
  },
  "validity": {
    "null_component_must_fail": true,
    "tags": [
      "rust",
      "skill",
      "rust-review"
    ]
  }
}
```
