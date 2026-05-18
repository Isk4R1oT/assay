# rust-skill-rust-deps

**Component:** `rust:rust-deps` (skill)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Diagnose and resolve Cargo dependency conflicts, add crates with correct version constraints and feature flags, and keep Cargo.toml and Cargo.lock consistent. success: Response identifies the transitive dependency causing the version split, proposes a concrete `[dependencies]` or `[patch]` edit that would unify the versions, and the proposed Cargo.toml change parses as valid TOML with a coherent semver constraint. realistic-failure: User asks to add a very new crate (published within the last month) whose exact API or features the model has not seen in training — the plugin may emit an incorrect feature flag or non-existent version number.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **conflict_root_cause_accuracy** [DRAFT] — Identified transitive chain matches what `cargo tree -d` actually reports for the dependency split
- **toml_validity** [DRAFT] — Proposed Cargo.toml edits parse as valid TOML and `cargo check` succeeds after applying them
- **feature_flag_correctness** [DRAFT] — Suggested crate feature names exist in the crate's published Cargo.toml on crates.io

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
    "disclosure": "rust-deps",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": true
  },
  "id": "rust-skill-rust-deps",
  "metrics": [
    {
      "essence": "Identified transitive chain matches what `cargo tree -d` actually reports for the dependency split",
      "human_verified": false,
      "kind": "judge",
      "name": "conflict_root_cause_accuracy"
    },
    {
      "essence": "Proposed Cargo.toml edits parse as valid TOML and `cargo check` succeeds after applying them",
      "human_verified": false,
      "kind": "judge",
      "name": "toml_validity"
    },
    {
      "essence": "Suggested crate feature names exist in the crate's published Cargo.toml on crates.io",
      "human_verified": false,
      "kind": "judge",
      "name": "feature_flag_correctness"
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
    "seed_id": "rust-deps"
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
    "ref": "rust:rust-deps"
  },
  "trigger": {
    "files": [],
    "input": "cargo tree shows two versions of serde \u2014 1.0.152 and 1.0.197 \u2014 why, and how do I collapse them?",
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
      "rust-deps"
    ]
  }
}
```
