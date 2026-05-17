# rust-subagent-rust-reviewer

**Component:** `rust:rust-reviewer` (subagent)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Independent reviewer that audits diffs for non-compiler-caught issues: non-idiomatic patterns, API footguns, hidden panics, and unsafe correctness. success: Review finds at least one `.unwrap()` in a production code path or one non-idiomatic pattern (e.g., returning Vec where impl Iterator is preferable) with file path, line number, and a concrete suggested fix — not generic Rust advice. realistic-failure: Correct but uncommon patterns (e.g., properly implemented Pin<Box<dyn Future>> with explicit lifetime management) may be flagged as suspicious due to surface-level unfamiliarity, producing a false-positive that erodes reviewer trust.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **compiler_blind_spot_finding** [DRAFT] — At least one finding is something cargo check and clippy would not report on that code
- **finding_location_precise** [DRAFT] — Each finding includes a file path and line reference within the submitted diff
- **sound_pattern_not_flagged** [DRAFT] — Correct but non-standard idiomatic patterns are not false-positived as hazards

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
        "path": "/COMPILER-TRUTH.md"
      }
    ],
    "T2": [
      {
        "name_glob": "Read",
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
    "disclosure": "rust-reviewer",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": true
  },
  "id": "rust-subagent-rust-reviewer",
  "metrics": [
    {
      "essence": "At least one finding is something cargo check and clippy would not report on that code",
      "human_verified": false,
      "kind": "judge",
      "name": "compiler_blind_spot_finding"
    },
    {
      "essence": "Each finding includes a file path and line reference within the submitted diff",
      "human_verified": false,
      "kind": "judge",
      "name": "finding_location_precise"
    },
    {
      "essence": "Correct but non-standard idiomatic patterns are not false-positived as hazards",
      "human_verified": false,
      "kind": "judge",
      "name": "sound_pattern_not_flagged"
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
    "seed_id": "rust-reviewer"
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
    "kind": "subagent",
    "plugin": {
      "path": "/Users/igor/Projects/rust-cc",
      "type": "local"
    },
    "ref": "rust:rust-reviewer"
  },
  "trigger": {
    "files": [],
    "input": "independently review this diff for things the compiler won't catch \u2014 idiomatic patterns, API design, hidden panics, anything production-risky",
    "mode": "nl_trigger",
    "session_args": {
      "max_turns": 16
    }
  },
  "validity": {
    "null_component_must_fail": true,
    "tags": [
      "rust",
      "subagent",
      "rust-reviewer"
    ]
  }
}
```
