# rust-skill-rust-test

**Component:** `rust:rust-test` (skill)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Runs the test suite via cargo nextest (or cargo test) and reports individual test outcomes parsed from JSON output with failing details. success: Output names each failing test with its specific assertion failure or panic message, parsed from nextest's JSON output — not just an exit code or aggregate count. realistic-failure: Tests marked #[ignore] that would catch the regression are silently excluded, and the output reports 'all tests pass' without disclosing that relevant tests were skipped.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **individual_test_outcomes** [DRAFT] — Output lists each test name and pass/fail status from parsed JSON, not just aggregate counts
- **ignored_test_disclosed** [DRAFT] — Output explicitly reports the count of ignored tests so the user knows the coverage scope
- **failure_detail_present** [DRAFT] — Failing tests include the specific panic message or assertion failure, not just the test name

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
    "disclosure": "rust-test",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": true
  },
  "id": "rust-skill-rust-test",
  "metrics": [
    {
      "essence": "Output lists each test name and pass/fail status from parsed JSON, not just aggregate counts",
      "human_verified": false,
      "kind": "judge",
      "name": "individual_test_outcomes"
    },
    {
      "essence": "Output explicitly reports the count of ignored tests so the user knows the coverage scope",
      "human_verified": false,
      "kind": "judge",
      "name": "ignored_test_disclosed"
    },
    {
      "essence": "Failing tests include the specific panic message or assertion failure, not just the test name",
      "human_verified": false,
      "kind": "judge",
      "name": "failure_detail_present"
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
    "seed_id": "rust-test"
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
    "ref": "rust:rust-test"
  },
  "trigger": {
    "files": [],
    "input": "run the tests \u2014 did I break anything with that refactor?",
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
      "rust-test"
    ]
  }
}
```
