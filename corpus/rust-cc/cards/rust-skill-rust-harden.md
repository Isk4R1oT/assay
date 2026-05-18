# rust-skill-rust-harden

**Component:** `rust:rust-harden` (skill)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Orchestrate the full hardening suite: exhaustive clippy lints, `cargo audit` CVE scan, mutation testing, and doc-test coverage — then surface a merge-blocking summary. success: Plugin produces a structured report with at minimum: clippy findings with dispositions, cargo audit advisory list (or clean), and mutation/test coverage score; report clearly marks whether the PR is safe to merge. realistic-failure: Crate has zero unit tests — mutation testing has no baseline and may produce a confusing score of 0/0; plugin should detect and warn rather than report a false 100% score.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **security_audit_executed** [DRAFT] — `cargo audit` actually ran and its advisory output (or clean bill) appears in the report
- **lint_exhaustiveness** [DRAFT] — All non-explicitly-allowed clippy lints were surfaced or addressed, not silently skipped
- **merge_verdict_present** [DRAFT] — Report concludes with an unambiguous go/no-go signal referencing specific blocking findings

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
    "disclosure": "rust-harden",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": true
  },
  "id": "rust-skill-rust-harden",
  "metrics": [
    {
      "essence": "`cargo audit` actually ran and its advisory output (or clean bill) appears in the report",
      "human_verified": false,
      "kind": "judge",
      "name": "security_audit_executed"
    },
    {
      "essence": "All non-explicitly-allowed clippy lints were surfaced or addressed, not silently skipped",
      "human_verified": false,
      "kind": "judge",
      "name": "lint_exhaustiveness"
    },
    {
      "essence": "Report concludes with an unambiguous go/no-go signal referencing specific blocking findings",
      "human_verified": false,
      "kind": "judge",
      "name": "merge_verdict_present"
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
    "seed_id": "rust-harden"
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
    "ref": "rust:rust-harden"
  },
  "trigger": {
    "files": [],
    "input": "pre-PR check \u2014 run the heavy checks on my payment-processing crate before I merge to main",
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
      "rust-harden"
    ]
  }
}
```
