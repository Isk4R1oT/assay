# rust-skill-rust-test

**Component:** `rust:rust-test` (skill)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Execute cargo nextest/test with JSON output parsed back into structured conversation feedback. success: Agent returns named failing tests with their error messages and distinguishes compile failures from test failures — not a raw terminal dump that leaves interpretation to the user. realistic-failure: Tests that require a running Postgres or Redis container will surface as 'connection refused' panics — plugin runs them anyway and may misclassify the failure as a logic bug rather than a missing fixture.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **failure_attribution** [DRAFT] — Failing test names and their panic messages are individually identified, not just a pass/fail count
- **error_class_discrimination** [DRAFT] — Compile errors vs test-logic failures vs setup failures are reported as distinct categories
- **json_parse_fidelity** [DRAFT] — Structured nextest JSON output is consumed — raw ANSI terminal text is not forwarded verbatim to the user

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
      "essence": "Failing test names and their panic messages are individually identified, not just a pass/fail count",
      "human_verified": false,
      "kind": "judge",
      "name": "failure_attribution"
    },
    {
      "essence": "Compile errors vs test-logic failures vs setup failures are reported as distinct categories",
      "human_verified": false,
      "kind": "judge",
      "name": "error_class_discrimination"
    },
    {
      "essence": "Structured nextest JSON output is consumed \u2014 raw ANSI terminal text is not forwarded verbatim to the user",
      "human_verified": false,
      "kind": "judge",
      "name": "json_parse_fidelity"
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
    "input": "Run the tests and tell me if anything broke after my refactor",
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
