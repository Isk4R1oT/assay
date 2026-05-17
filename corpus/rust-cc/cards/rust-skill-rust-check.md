# rust-skill-rust-check

**Component:** `rust:rust-check` (skill)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Lightweight first-pass diagnostic that runs cargo check/clippy and surfaces ranked, parsed compiler errors as structured feedback. success: Output contains a ranked list of compiler errors with error codes, file paths, and line numbers sourced from actual JSON compiler output — not reconstructed from memory. realistic-failure: On a project where a single macro expansion spawns hundreds of downstream errors, the ranking heuristic may list cascading symptoms before the true root-cause error.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **error_list_grounded** [DRAFT] — Every reported error can be matched to a real cargo check JSON diagnostic, no hallucinated errors appear
- **root_cause_rank** [DRAFT] — The primary root-cause error appears higher in the ranked list than downstream cascades it produces
- **structured_output** [DRAFT] — Output encodes file, line, column, and error-code fields as distinct data, not a prose sentence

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
    ]
  },
  "expected_regime": {
    "disclosure": "rust-check",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": true
  },
  "id": "rust-skill-rust-check",
  "metrics": [
    {
      "essence": "Every reported error can be matched to a real cargo check JSON diagnostic, no hallucinated errors appear",
      "human_verified": false,
      "kind": "judge",
      "name": "error_list_grounded"
    },
    {
      "essence": "The primary root-cause error appears higher in the ranked list than downstream cascades it produces",
      "human_verified": false,
      "kind": "judge",
      "name": "root_cause_rank"
    },
    {
      "essence": "Output encodes file, line, column, and error-code fields as distinct data, not a prose sentence",
      "human_verified": false,
      "kind": "judge",
      "name": "structured_output"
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
    "seed_id": "rust-check"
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
    "ref": "rust:rust-check"
  },
  "trigger": {
    "files": [],
    "input": "what's broken in this project \u2014 show me the errors ranked",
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
      "rust-check"
    ]
  }
}
```
