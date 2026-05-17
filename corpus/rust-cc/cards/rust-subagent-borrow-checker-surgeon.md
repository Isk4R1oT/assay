# rust-subagent-borrow-checker-surgeon

**Component:** `rust:borrow-checker-surgeon` (subagent)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Specialist agent for the borrow-conflict, lifetime, move, and trait-bound error families that generalist LLMs handle worst empirically. success: Produces a compiling solution that is architecturally sound (e.g., restructuring ownership, using Arc/Rc, or Pin appropriately) verified by cargo check exit 0, without introducing gratuitous unsafe blocks. realistic-failure: For lifetime variance issues involving contravariant lifetimes in function pointer types, the specialist may emit variance annotations that compile in isolation but are unsound under substitution.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **compiler_verified_fix** [DRAFT] — Proposed fix is confirmed by actual cargo check exit 0, not by the agent's assertion that it should work
- **no_gratuitous_unsafe** [DRAFT] — Fix avoids unsafe blocks unless the problem genuinely requires them, and any unsafe usage is explicitly justified
- **architectural_soundness** [DRAFT] — Fix does not paper over the lifetime issue with excessive cloning or a semantics-changing workaround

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
    "disclosure": "borrow-checker-surgeon",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": true
  },
  "id": "rust-subagent-borrow-checker-surgeon",
  "metrics": [
    {
      "essence": "Proposed fix is confirmed by actual cargo check exit 0, not by the agent's assertion that it should work",
      "human_verified": false,
      "kind": "judge",
      "name": "compiler_verified_fix"
    },
    {
      "essence": "Fix avoids unsafe blocks unless the problem genuinely requires them, and any unsafe usage is explicitly justified",
      "human_verified": false,
      "kind": "judge",
      "name": "no_gratuitous_unsafe"
    },
    {
      "essence": "Fix does not paper over the lifetime issue with excessive cloning or a semantics-changing workaround",
      "human_verified": false,
      "kind": "judge",
      "name": "architectural_soundness"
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
    "input": "I have a struct that holds a reference to its own Vec and I'm getting E0515 \u2014 the borrow doesn't live long enough. I need this to work without cloning the whole Vec on every access. Fix it.",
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
      "borrow-checker-surgeon"
    ]
  }
}
```
