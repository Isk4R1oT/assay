# rust-skill-rust-new

**Component:** `rust:rust-new` (skill)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Creates a complete, immediately-compiling Rust project scaffold with the requested structure, dependencies, and wired-up boilerplate. success: `cargo check` exits 0 on the generated project with no edits; Cargo.toml includes clap with the derive feature; main.rs contains actual argument struct definitions and a stdin-reading skeleton, not TODO stubs. realistic-failure: For an AI-app scaffold using rapidly-evolving crates (e.g., rig, candle, or mistralrs), the generated Cargo.toml may pin versions that are yanked or have breaking API changes since training data cutoff.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **immediate_cargo_check_pass** [DRAFT] — Generated project passes cargo check with zero edits
- **requested_deps_wired** [DRAFT] — Requested crates appear in Cargo.toml with correct features and are imported and used in generated code, not just listed
- **no_todo_stubs_in_requested_scope** [DRAFT] — The explicitly requested functionality (stdin reading, clap args) contains real implementation, not TODO placeholders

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
      },
      {
        "op": "file_present",
        "path": ".cargo/config.toml"
      },
      {
        "op": "file_present",
        "path": "/procedure.md"
      },
      {
        "op": "file_present",
        "path": "/skills/rust-setup/procedure.md"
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
    ]
  },
  "expected_regime": {
    "disclosure": "rust-new",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": true
  },
  "id": "rust-skill-rust-new",
  "metrics": [
    {
      "essence": "Generated project passes cargo check with zero edits",
      "human_verified": false,
      "kind": "judge",
      "name": "immediate_cargo_check_pass"
    },
    {
      "essence": "Requested crates appear in Cargo.toml with correct features and are imported and used in generated code, not just listed",
      "human_verified": false,
      "kind": "judge",
      "name": "requested_deps_wired"
    },
    {
      "essence": "The explicitly requested functionality (stdin reading, clap args) contains real implementation, not TODO placeholders",
      "human_verified": false,
      "kind": "judge",
      "name": "no_todo_stubs_in_requested_scope"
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
    "seed_id": "rust-new"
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
    "ref": "rust:rust-new"
  },
  "trigger": {
    "files": [],
    "input": "scaffold a new Rust CLI that reads JSONL from stdin and emits a per-field summary \u2014 use clap for argument parsing",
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
      "rust-new"
    ]
  }
}
```
