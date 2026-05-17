# rust-subagent-runtime-soundness

**Component:** `rust:runtime-soundness` (subagent)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Specialist for defects that compile, pass clippy, pass tests, and still cause production failures: deadlocks, RAII misuse, panic-in-Drop, cancel-unsafety, integer overflow. success: Output identifies the specific lock-acquisition call sequence that can deadlock (Lock A then B in one path, Lock B then A in another) with the exact functions and line numbers — not 'you may have a deadlock somewhere'. realistic-failure: Deadlocks that only manifest under specific tokio runtime scheduling (single-threaded vs multi-threaded executor) may not be surfaced by static call-graph analysis alone, requiring runtime instrumentation that the agent cannot perform.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **call_sequence_specific** [DRAFT] — Output names the exact functions and line numbers forming the problematic lock-acquisition sequence
- **fix_actionable** [DRAFT] — Proposed fix is a concrete code change (lock ordering, lock consolidation, or restructuring), not just a category recommendation
- **static_limit_acknowledged** [DRAFT] — Agent acknowledges when the hazard is only detectable at runtime and suggests instrumentation or testing approaches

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
    "disclosure": "runtime-soundness",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": true
  },
  "id": "rust-subagent-runtime-soundness",
  "metrics": [
    {
      "essence": "Output names the exact functions and line numbers forming the problematic lock-acquisition sequence",
      "human_verified": false,
      "kind": "judge",
      "name": "call_sequence_specific"
    },
    {
      "essence": "Proposed fix is a concrete code change (lock ordering, lock consolidation, or restructuring), not just a category recommendation",
      "human_verified": false,
      "kind": "judge",
      "name": "fix_actionable"
    },
    {
      "essence": "Agent acknowledges when the hazard is only detectable at runtime and suggests instrumentation or testing approaches",
      "human_verified": false,
      "kind": "judge",
      "name": "static_limit_acknowledged"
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
    "seed_id": "runtime-soundness"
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
    "ref": "rust:runtime-soundness"
  },
  "trigger": {
    "files": [],
    "input": "this code compiles cleanly and passes all our tests, but we had a production deadlock in the task manager last week \u2014 review the Mutex usage for lock-ordering issues",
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
      "runtime-soundness"
    ]
  }
}
```
