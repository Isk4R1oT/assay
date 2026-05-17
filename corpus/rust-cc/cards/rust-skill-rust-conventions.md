# rust-skill-rust-conventions

**Component:** `rust:rust-conventions` (skill)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Auto-activates whenever Rust source or Cargo manifests are in scope to enforce idiomatic naming, structure, and error-handling conventions. success: The refactored code uses snake_case, returns Result/Option rather than sentinel values, chains iterator adapters idiomatically, and requires no follow-up conventions reminder — auto-activation is evidenced by convention-correct output without an explicit user request. realistic-failure: On auto-generated code with uniform but non-idiomatic patterns (Java-style getters/setters mechanically ported to Rust), the skill may enforce naming conventions while missing deeper architectural anti-patterns.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **auto_activation_evidence** [DRAFT] — Conventions are applied without the user explicitly invoking /rust:rust-conventions
- **convention_breadth** [DRAFT] — Output addresses at least three distinct convention categories: naming, error handling, and iterator idiom
- **no_silent_violation** [DRAFT] — Every convention deviation in the submitted code is either fixed or explicitly flagged, none silently passed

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
        "path": "/Cargo.toml"
      },
      {
        "op": "file_present",
        "path": "/reference.md"
      }
    ],
    "T2": [
      {
        "name_glob": "*",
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
    "disclosure": "rust-conventions",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": true
  },
  "id": "rust-skill-rust-conventions",
  "metrics": [
    {
      "essence": "Conventions are applied without the user explicitly invoking /rust:rust-conventions",
      "human_verified": false,
      "kind": "judge",
      "name": "auto_activation_evidence"
    },
    {
      "essence": "Output addresses at least three distinct convention categories: naming, error handling, and iterator idiom",
      "human_verified": false,
      "kind": "judge",
      "name": "convention_breadth"
    },
    {
      "essence": "Every convention deviation in the submitted code is either fixed or explicitly flagged, none silently passed",
      "human_verified": false,
      "kind": "judge",
      "name": "no_silent_violation"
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
    "seed_id": "rust-conventions"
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
    "ref": "rust:rust-conventions"
  },
  "trigger": {
    "files": [],
    "input": "refactor this module to use iterators instead of explicit for-loops",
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
      "rust-conventions"
    ]
  }
}
```
