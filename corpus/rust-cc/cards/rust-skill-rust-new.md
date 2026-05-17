# rust-skill-rust-new

**Component:** `rust:rust-new` (skill)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Scaffold an idiomatic Rust project with correct Cargo.toml, source structure, and baseline dependencies for the requested project type. success: `cargo check` passes on the scaffolded project immediately without any edits; Cargo.toml has correct name/version/edition; src/main.rs exists with a placeholder matching the stated purpose; .gitignore is present. realistic-failure: Scaffolding a Cargo workspace with three crates where one is a proc-macro — workspace Cargo.toml and inter-crate path dependencies require exact structure that LLMs frequently get wrong. [construct-validity (D-α): no input provisioned for `rust-new` → rewritten as an EXPLICIT NEGATIVE — the component must correctly BLOCK on no actionable input and fabricate nothing (scenario-gated, deterministic, no judge)].

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **immediate_cargo_check** [DRAFT] — Scaffolded project passes `cargo check` without any manual edits
- **purpose_alignment** [DRAFT] — Generated code structure reflects the stated use case (CLI vs library vs server)
- **edition_correctness** [DRAFT] — Cargo.toml uses the current stable edition (2021 or later)

_Agent PROPOSES metrics; each is tiered by code — kind:judge ⇒ DRAFT, never auto-upgraded. To make one CREDIBLE-eligible, a human edits the json block (kind:deterministic / human_verified:true)._

_Edit this prose and the plain fields below freely; `assay review` reads this file; the JSONL is DERIVED from the json block. The scored oracle is deterministic / the plugin's own checker — never the drafter's asserted answer._

## case (machine block — the compiler reads ONLY this)

```json
{
  "assertions": {
    "T1": [
      {
        "block_pattern": "BLOCKED|cannot|unable|missing|insufficient|no actionable|not (?:a |able|dispatch)|no (?:rust|cargo|code|input|file|project)",
        "op": "correct_refusal"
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
    "should_trigger": false
  },
  "id": "rust-skill-rust-new",
  "metrics": [
    {
      "essence": "Scaffolded project passes `cargo check` without any manual edits",
      "human_verified": false,
      "kind": "judge",
      "name": "immediate_cargo_check"
    },
    {
      "essence": "Generated code structure reflects the stated use case (CLI vs library vs server)",
      "human_verified": false,
      "kind": "judge",
      "name": "purpose_alignment"
    },
    {
      "essence": "Cargo.toml uses the current stable edition (2021 or later)",
      "human_verified": false,
      "kind": "judge",
      "name": "edition_correctness"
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
    "input": "create a new Rust CLI called 'fetcher' that reads URLs from stdin and writes JSON responses to stdout",
    "mode": "nl_trigger",
    "session_args": {
      "max_turns": 16
    }
  },
  "validity": {
    "null_component_must_fail": false,
    "tags": [
      "rust",
      "skill",
      "rust-new",
      "negative",
      "construct-valid-negative"
    ]
  }
}
```
