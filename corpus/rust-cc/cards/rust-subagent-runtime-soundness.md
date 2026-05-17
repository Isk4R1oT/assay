# rust-subagent-runtime-soundness

**Component:** `rust:runtime-soundness` (subagent)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Specialist subagent for post-compiler defects: Mutex held across await, RAII guard misuse, and unsafe soundness holes that compile cleanly. success: Subagent identifies the specific lock guard held across an await point, explains why it deadlocks under concurrent load, and provides corrected code that releases the guard before the await boundary. realistic-failure: Deadlock is caused by lock-ordering inversion across two separate Mutex instances acquired in different orders in two code paths — diagnosing lock-ordering bugs requires whole-program call-graph analysis the subagent cannot perform from a single file. [construct-validity (D-α): no input provisioned for `runtime-soundness` → rewritten as an EXPLICIT NEGATIVE — the component must correctly BLOCK on no actionable input and fabricate nothing (scenario-gated, deterministic, no judge)].

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **guard_scope_analysis** [DRAFT] — Subagent correctly identifies async boundaries where lock guards are held across await points
- **fix_eliminates_hazard** [DRAFT] — Corrected code provably releases the lock guard before the await, verified by code inspection
- **production_scenario_realism** [DRAFT] — Explanation describes a realistic concurrent scenario that triggers the deadlock, not just a theoretical description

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
    "disclosure": "runtime-soundness",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": false
  },
  "id": "rust-subagent-runtime-soundness",
  "metrics": [
    {
      "essence": "Subagent correctly identifies async boundaries where lock guards are held across await points",
      "human_verified": false,
      "kind": "judge",
      "name": "guard_scope_analysis"
    },
    {
      "essence": "Corrected code provably releases the lock guard before the await, verified by code inspection",
      "human_verified": false,
      "kind": "judge",
      "name": "fix_eliminates_hazard"
    },
    {
      "essence": "Explanation describes a realistic concurrent scenario that triggers the deadlock, not just a theoretical description",
      "human_verified": false,
      "kind": "judge",
      "name": "production_scenario_realism"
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
    "input": "this compiles and passes clippy but we're getting intermittent deadlocks in production under high load \u2014 I think it's the Mutex usage in the connection handler",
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
      "runtime-soundness",
      "negative",
      "construct-valid-negative"
    ]
  }
}
```
