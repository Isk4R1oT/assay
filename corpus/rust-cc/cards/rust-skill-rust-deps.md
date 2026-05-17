# rust-skill-rust-deps

**Component:** `rust:rust-deps` (skill)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Add, upgrade, or resolve Cargo dependencies with correct version specs and feature flags. success: Cargo.toml gains `tokio = { version = "1", features = ["full"] }` (or a precise feature list), `cargo check` passes after the change, and no duplicate tokio versions appear in `cargo tree`. realistic-failure: Adding a crate that introduces a transitive dependency conflict with an already-pinned version — deps skill alone cannot resolve this without spawning dep-doctor.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **toml_correctness** [DRAFT] — Generated Cargo.toml addition uses correct TOML syntax with precise version constraint and features list
- **post_add_green** [DRAFT] — cargo check exits 0 immediately after the dependency is added without manual intervention
- **no_version_duplication** [DRAFT] — cargo tree shows no duplicate major versions of the newly added crate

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
      "essence": "Generated Cargo.toml addition uses correct TOML syntax with precise version constraint and features list",
      "human_verified": false,
      "kind": "judge",
      "name": "toml_correctness"
    },
    {
      "essence": "cargo check exits 0 immediately after the dependency is added without manual intervention",
      "human_verified": false,
      "kind": "judge",
      "name": "post_add_green"
    },
    {
      "essence": "cargo tree shows no duplicate major versions of the newly added crate",
      "human_verified": false,
      "kind": "judge",
      "name": "no_version_duplication"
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
    "input": "add the tokio crate with the full feature set so I can use the async runtime, TCP listeners, and timers",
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
