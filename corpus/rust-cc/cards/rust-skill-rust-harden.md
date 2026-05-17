# rust-skill-rust-harden

**Component:** `rust:rust-harden` (skill)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Executes the full pre-PR hardening suite: mutation testing, cargo audit, and production-hazard review beyond what the compiler catches. success: Output report covers cargo audit vulnerability findings, mutation test score (% mutants killed), and at least one production-hazard category (panic paths, lock misuse, cancel-unsafety) — not just a compilation status. realistic-failure: On a large codebase, cargo-mutants may exhaust its default timeout budget and report partial results that are mistaken for a complete run.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **audit_result_present** [DRAFT] — Report includes cargo audit output with vulnerability count or explicit clean confirmation
- **mutation_score_present** [DRAFT] — Report includes a numeric mutation test score or explicit count of surviving mutants
- **hazard_category_covered** [DRAFT] — At least one runtime-hazard category is evaluated and reported, not just static linting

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
      "essence": "Report includes cargo audit output with vulnerability count or explicit clean confirmation",
      "human_verified": false,
      "kind": "judge",
      "name": "audit_result_present"
    },
    {
      "essence": "Report includes a numeric mutation test score or explicit count of surviving mutants",
      "human_verified": false,
      "kind": "judge",
      "name": "mutation_score_present"
    },
    {
      "essence": "At least one runtime-hazard category is evaluated and reported, not just static linting",
      "human_verified": false,
      "kind": "judge",
      "name": "hazard_category_covered"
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
    "input": "run the heavy checks before I open this PR \u2014 mutation testing and a security audit of the deps",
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
