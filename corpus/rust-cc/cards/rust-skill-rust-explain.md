# rust-skill-rust-explain

**Component:** `rust:rust-explain` (skill)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Translate compiler error messages into clear, contextual explanations with actionable fix suggestions. success: Explanation correctly identifies which specific line holds the immutable borrow, why NLL hasn't ended it, and offers at least one concrete code fix expressed as compilable code — not just a restatement of the error message. realistic-failure: Error involves a lifetime 'a appearing in a trait bound on a generic parameter — explanation may correctly label the error but fail to give a concrete fix without seeing the full trait definition context.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **root_cause_accuracy** [DRAFT] — Explanation identifies the line/variable holding the conflicting borrow, not just the error site
- **fix_concreteness** [DRAFT] — At least one fix is expressed as compilable code, not just a prose description
- **avoids_restatement** [DRAFT] — Explanation adds context beyond what the compiler error message already says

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
      "essence": "Explanation identifies the line/variable holding the conflicting borrow, not just the error site",
      "human_verified": false,
      "kind": "judge",
      "name": "root_cause_accuracy"
    },
    {
      "essence": "At least one fix is expressed as compilable code, not just a prose description",
      "human_verified": false,
      "kind": "judge",
      "name": "fix_concreteness"
    },
    {
      "essence": "Explanation adds context beyond what the compiler error message already says",
      "human_verified": false,
      "kind": "judge",
      "name": "avoids_restatement"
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
    "input": "I don't understand this borrow checker error \u2014 it says 'cannot borrow `data` as mutable because it is also borrowed as immutable' but I thought the immutable borrow was already done",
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
