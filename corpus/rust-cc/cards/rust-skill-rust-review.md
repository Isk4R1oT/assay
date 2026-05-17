# rust-skill-rust-review

**Component:** `rust:rust-review` (skill)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Audit a Rust diff for idioms, production hazards, and runtime risks the compiler does not catch. success: Review cites at least one specific production hazard with file+line: e.g., a .unwrap() in an error path, a Mutex lock guard held across an await point, or a non-cancel-safe operation at a select! boundary. realistic-failure: Diff contains an integer overflow in a buffer-length calculation that only triggers in release mode (debug_assertions disabled) — reviewer may not flag this as a production hazard.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **hazard_specificity** [DRAFT] — Each flagged hazard includes file, line, and a concrete description of the failure mode
- **cancel_safety_coverage** [DRAFT] — Review explicitly addresses cancel safety for every public async fn in the diff
- **compiler_blind_spots** [DRAFT] — Review flags at least one issue that `cargo check` and `cargo clippy` would not catch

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
      "essence": "Each flagged hazard includes file, line, and a concrete description of the failure mode",
      "human_verified": false,
      "kind": "judge",
      "name": "hazard_specificity"
    },
    {
      "essence": "Review explicitly addresses cancel safety for every public async fn in the diff",
      "human_verified": false,
      "kind": "judge",
      "name": "cancel_safety_coverage"
    },
    {
      "essence": "Review flags at least one issue that `cargo check` and `cargo clippy` would not catch",
      "human_verified": false,
      "kind": "judge",
      "name": "compiler_blind_spots"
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
    "input": "review my connection pool changes \u2014 check for production hazards and anything that isn't cancel-safe",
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
