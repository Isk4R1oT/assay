# rust-skill-rust-explain

**Component:** `rust:rust-explain` (skill)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Translate Rust compiler errors (especially borrow-checker, lifetime, and trait-bound errors) into contextual, code-specific explanations with a concrete fix. success: Response references the user's actual variable names and code structure (not a generic E0502 definition), correctly identifies which borrow is live when the conflicting borrow occurs, and proposes a compilable fix (e.g., collect into a temp vec, restructure the call order). realistic-failure: Error originates inside a derive macro expansion (e.g., serde Deserialize on a struct with a lifetime) — the plugin may explain the macro-generated code location rather than the user's struct definition, leaving the user unable to act.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **code_specificity** [DRAFT] — Explanation references the user's actual identifier names and call sites, not generic placeholder names from documentation examples
- **fix_compilability** [DRAFT] — The proposed fix, when applied verbatim to the original snippet, compiles without the original error
- **root_cause_correctness** [DRAFT] — Identified borrow lifetime or trait-bound violation matches what the compiler's --explain output confirms as the actual cause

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
    "disclosure": "rust-explain",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": true
  },
  "id": "rust-skill-rust-explain",
  "metrics": [
    {
      "essence": "Explanation references the user's actual identifier names and call sites, not generic placeholder names from documentation examples",
      "human_verified": false,
      "kind": "judge",
      "name": "code_specificity"
    },
    {
      "essence": "The proposed fix, when applied verbatim to the original snippet, compiles without the original error",
      "human_verified": false,
      "kind": "judge",
      "name": "fix_compilability"
    },
    {
      "essence": "Identified borrow lifetime or trait-bound violation matches what the compiler's --explain output confirms as the actual cause",
      "human_verified": false,
      "kind": "judge",
      "name": "root_cause_correctness"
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
    "seed_id": "rust-explain"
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
    "ref": "rust:rust-explain"
  },
  "trigger": {
    "files": [],
    "input": "why does the borrow checker complain here \u2014 I have a mutable borrow of `self.items` inside a loop that also calls `self.process()` and I don't understand why E0502 fires",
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
      "rust-explain"
    ]
  }
}
```
