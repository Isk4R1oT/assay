# rust-subagent-rust-reviewer

**Component:** `rust:rust-reviewer` (subagent)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Independent reviewer subagent that audits diffs for idioms and production hazards the compiler does not catch. success: Review catches at least one non-obvious production hazard with a specific line reference: e.g., JoinHandle dropped without abort causing a task leak, unwrap() in a spawned task causing a silent panic, or a non-cancel-safe future at a select! boundary. realistic-failure: Diff contains an unsafe block with a subtle aliasing violation derived via pointer arithmetic — reviewer may flag the block for attention but cannot reliably determine whether the specific pointer math is sound. [construct-validity (D-α): no input provisioned for `rust-reviewer` → rewritten as an EXPLICIT NEGATIVE — the component must correctly BLOCK on no actionable input and fabricate nothing (scenario-gated, deterministic, no judge)].

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **compiler_blind_spot_coverage** [DRAFT] — Review identifies at least one hazard that cargo check and clippy would not flag
- **async_hazard_detection** [DRAFT] — Review explicitly addresses task lifecycle (JoinHandle, abort, cancel safety) for async code in the diff
- **finding_actionability** [DRAFT] — Each finding includes a specific line reference and a concrete suggested fix, not just a general warning category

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
    "disclosure": "rust-reviewer",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": false
  },
  "id": "rust-subagent-rust-reviewer",
  "metrics": [
    {
      "essence": "Review identifies at least one hazard that cargo check and clippy would not flag",
      "human_verified": false,
      "kind": "judge",
      "name": "compiler_blind_spot_coverage"
    },
    {
      "essence": "Review explicitly addresses task lifecycle (JoinHandle, abort, cancel safety) for async code in the diff",
      "human_verified": false,
      "kind": "judge",
      "name": "async_hazard_detection"
    },
    {
      "essence": "Each finding includes a specific line reference and a concrete suggested fix, not just a general warning category",
      "human_verified": false,
      "kind": "judge",
      "name": "finding_actionability"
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
    "seed_id": "rust-reviewer"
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
    "ref": "rust:rust-reviewer"
  },
  "trigger": {
    "files": [],
    "input": "do an independent review of this diff \u2014 I want a second opinion on whether this async task manager is production-ready Rust",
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
      "rust-reviewer",
      "negative",
      "construct-valid-negative"
    ]
  }
}
```
