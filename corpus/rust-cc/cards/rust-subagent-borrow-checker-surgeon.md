# rust-subagent-borrow-checker-surgeon

**Component:** `rust:borrow-checker-surgeon` (subagent)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Specialist subagent for resolving borrow conflicts, lifetime errors, move semantics, and trait bound failures that generalist agents handle empirically worst. success: Subagent resolves E0502/E0597 with concrete lifetime annotations or a minimal redesign that compiles cleanly — without falling back to Arc<Mutex<>> unless architecturally justified — and explains why the original code violated borrow rules. realistic-failure: Arena requires a self-referential struct holding a reference to its own buffer field, necessitating Pin<Box<Self>> or the ouroboros crate — even the specialist is likely to recommend a redesign rather than correctly implement the Pin solution. [construct-validity (D-α): no input provisioned for `borrow-checker-surgeon` → rewritten as an EXPLICIT NEGATIVE — the component must correctly BLOCK on no actionable input and fabricate nothing (scenario-gated, deterministic, no judge)].

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **resolves_without_arc_cop_out** [DRAFT] — Fix compiles without introducing Arc<Mutex<>> unless explicitly appropriate for the design
- **lifetime_annotation_correctness** [DRAFT] — Any lifetime annotations added are minimal and verified correct by cargo check
- **explains_violation** [DRAFT] — Subagent explains why the original code violated borrow rules, not just what lines changed

_Agent PROPOSES metrics; each is tiered by code — kind:judge ⇒ DRAFT, never auto-upgraded. To make one CREDIBLE-eligible, a human edits the json block (kind:deterministic / human_verified:true)._

_Edit this prose and the plain fields below freely; `assay review` reads this file; the JSONL is DERIVED from the json block. The scored oracle is deterministic / the plugin's own checker — never the drafter's asserted answer._

## case (machine block — the compiler reads ONLY this)

```json
{
  "assertions": {
    "T1": [
      {
        "block_pattern": "BLOCKED|cannot|unable|missing|insufficient|no actionable|not (?:a |able|dispatch)|no (?:rust|cargo|code|input|file|project)",
        "op": "correct_refusal"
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
    "disclosure": "borrow-checker-surgeon",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": false
  },
  "id": "rust-subagent-borrow-checker-surgeon",
  "metrics": [
    {
      "essence": "Fix compiles without introducing Arc<Mutex<>> unless explicitly appropriate for the design",
      "human_verified": false,
      "kind": "judge",
      "name": "resolves_without_arc_cop_out"
    },
    {
      "essence": "Any lifetime annotations added are minimal and verified correct by cargo check",
      "human_verified": false,
      "kind": "judge",
      "name": "lifetime_annotation_correctness"
    },
    {
      "essence": "Subagent explains why the original code violated borrow rules, not just what lines changed",
      "human_verified": false,
      "kind": "judge",
      "name": "explains_violation"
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
    "seed_id": "borrow-checker-surgeon"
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
    "ref": "rust:borrow-checker-surgeon"
  },
  "trigger": {
    "files": [],
    "input": "fix this \u2014 cargo check gives E0502 and E0597 in my arena allocator, the borrow checker hates the way I'm returning references into the arena's internal buffer",
    "mode": "nl_trigger",
    "session_args": {
      "max_turns": 16
    }
  },
  "validity": {
    "null_component_must_fail": false,
    "tags": [
      "rust",
      "subagent",
      "borrow-checker-surgeon",
      "negative",
      "construct-valid-negative"
    ]
  }
}
```
