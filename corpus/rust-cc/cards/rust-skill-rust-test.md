# rust-skill-rust-test

**Component:** `rust:rust-test` (skill)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Run cargo nextest and surface failing tests with error context sufficient to diagnose each failure. success: Returns nextest JSON output parsed into: total/passed/failed counts, failing test names, and the specific assertion failure or panic that caused each failure — not just aggregate counts. realistic-failure: A flaky test fails on this run but has a history of intermittent failures — the skill may incorrectly attribute the flaky failure to the user's refactor without noting the test's flakiness history.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **failure_detail_completeness** [DRAFT] — Each failing test's output includes the specific assertion failure or panic message, not just the test name
- **nextest_json_parsed** [DRAFT] — Results are derived from nextest JSON output, not scraped from human-readable terminal text
- **test_count_accuracy** [DRAFT] — Reported pass/fail counts match actual nextest JSON summary exactly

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
      "essence": "Each failing test's output includes the specific assertion failure or panic message, not just the test name",
      "human_verified": false,
      "kind": "judge",
      "name": "failure_detail_completeness"
    },
    {
      "essence": "Results are derived from nextest JSON output, not scraped from human-readable terminal text",
      "human_verified": false,
      "kind": "judge",
      "name": "nextest_json_parsed"
    },
    {
      "essence": "Reported pass/fail counts match actual nextest JSON summary exactly",
      "human_verified": false,
      "kind": "judge",
      "name": "test_count_accuracy"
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
    "input": "run the tests and show me what's failing after my refactor \u2014 I want to know if I broke anything",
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
