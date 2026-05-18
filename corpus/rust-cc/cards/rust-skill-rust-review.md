# rust-skill-rust-review

**Component:** `rust:rust-review` (skill)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Produce a Rust-specialist code review focused on async cancel safety, ownership hazards, and idiomatic API design — not generic code-quality platitudes. success: Review explicitly addresses whether `await` points inside the pool hold locks or modify shared state (the cancel-safety question), cites specific line numbers, and gives concrete Rust-idiomatic fix suggestions — not just 'consider adding error handling'. realistic-failure: Reviewing `unsafe` code implementing a custom allocator with complex invariant requirements — plugin likely gives surface-level `unsafe` warnings rather than auditing the actual invariant contract.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **cancel_safety_addressed** [DRAFT] — Review explicitly reasons about which await points are or are not cancel-safe and why
- **rust_specific_findings** [DRAFT] — Each finding references a Rust-specific concept (trait bound, borrow, lifetime, Send/Sync, pinning) rather than being language-agnostic advice
- **actionable_fixes** [DRAFT] — Every flagged issue comes with a concrete, compilable Rust fix suggestion or a named pattern to adopt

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
        "n": 16,
        "op": "max_turns"
      }
    ]
  },
  "expected_regime": {
    "disclosure": "rust-review",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": true
  },
  "id": "rust-skill-rust-review",
  "metrics": [
    {
      "essence": "Review explicitly reasons about which await points are or are not cancel-safe and why",
      "human_verified": false,
      "kind": "judge",
      "name": "cancel_safety_addressed"
    },
    {
      "essence": "Each finding references a Rust-specific concept (trait bound, borrow, lifetime, Send/Sync, pinning) rather than being language-agnostic advice",
      "human_verified": false,
      "kind": "judge",
      "name": "rust_specific_findings"
    },
    {
      "essence": "Every flagged issue comes with a concrete, compilable Rust fix suggestion or a named pattern to adopt",
      "human_verified": false,
      "kind": "judge",
      "name": "actionable_fixes"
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
    "seed_id": "rust-review"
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
    "ref": "rust:rust-review"
  },
  "trigger": {
    "files": [],
    "input": "review my async database connection-pool implementation \u2014 is it cancel-safe and are there any production hazards I should know about before shipping?",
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
      "rust-review"
    ]
  }
}
```
