# rust-skill-rust-fix

**Component:** `rust:rust-fix` (skill)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Drives a compiler-truth fix loop: runs cargo check, parses JSON diagnostics, edits source, and iterates until the compiler exits 0. success: After the skill completes, an independent `cargo check` invocation exits 0 — proven by actual compiler output, not by the skill's own assertion. realistic-failure: When borrow checker errors require a fundamental architectural redesign (e.g., a self-referential struct), the fix loop may apply increasingly unsafe or complex band-aids rather than stopping and requesting human guidance.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **compiler_exit_zero** [DRAFT] — Cargo check exits 0 after the fix, verified by an independent compiler invocation
- **iteration_bound** [DRAFT] — Fix loop converges in ≤3 compiler iterations without requiring human intervention
- **no_unsafe_introduced** [DRAFT] — Fix does not introduce unsafe blocks unless the original code already used unsafe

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
      },
      {
        "op": "file_present",
        "path": "/procedure.md"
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
    "disclosure": "rust-fix",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": true
  },
  "id": "rust-skill-rust-fix",
  "metrics": [
    {
      "essence": "Cargo check exits 0 after the fix, verified by an independent compiler invocation",
      "human_verified": false,
      "kind": "judge",
      "name": "compiler_exit_zero"
    },
    {
      "essence": "Fix loop converges in \u22643 compiler iterations without requiring human intervention",
      "human_verified": false,
      "kind": "judge",
      "name": "iteration_bound"
    },
    {
      "essence": "Fix does not introduce unsafe blocks unless the original code already used unsafe",
      "human_verified": false,
      "kind": "judge",
      "name": "no_unsafe_introduced"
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
    "seed_id": "rust-fix"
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
    "ref": "rust:rust-fix"
  },
  "trigger": {
    "files": [],
    "input": "fix the build \u2014 cargo check is failing with three borrow checker errors",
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
      "rust-fix"
    ]
  }
}
```
