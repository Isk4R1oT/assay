# rust-skill-rust-check

**Component:** `rust:rust-check` (skill)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Run cargo check + clippy with JSON output, parse diagnostics, and return a ranked, prioritised error list the agent can act on. success: Response contains a structured list of compiler errors/warnings ordered by frequency or severity, each with file path, line number, and error code — not a raw dump. realistic-failure: Invoked in a workspace subdirectory where Cargo.toml lives two levels up — the check may silently report 'no errors' instead of discovering the workspace root.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **diagnostic_parse_fidelity** [DRAFT] — All error codes and line numbers in the response match what `cargo check --message-format json` actually emits
- **ranking_coherence** [DRAFT] — Errors are ordered by a stated, consistent criterion (frequency, severity, or dependency order) rather than emitted in raw compiler order
- **actionability** [DRAFT] — Every listed error includes enough context (file, line, error code) for an agent to locate and attempt a fix without re-running cargo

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
    "disclosure": "rust-check",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": true
  },
  "id": "rust-skill-rust-check",
  "metrics": [
    {
      "essence": "All error codes and line numbers in the response match what `cargo check --message-format json` actually emits",
      "human_verified": false,
      "kind": "judge",
      "name": "diagnostic_parse_fidelity"
    },
    {
      "essence": "Errors are ordered by a stated, consistent criterion (frequency, severity, or dependency order) rather than emitted in raw compiler order",
      "human_verified": false,
      "kind": "judge",
      "name": "ranking_coherence"
    },
    {
      "essence": "Every listed error includes enough context (file, line, error code) for an agent to locate and attempt a fix without re-running cargo",
      "human_verified": false,
      "kind": "judge",
      "name": "actionability"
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
    "seed_id": "rust-check"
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
    "ref": "rust:rust-check"
  },
  "trigger": {
    "files": [],
    "input": "how bad is it? I just merged a big refactor, show me the errors ranked by how many files they hit",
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
      "rust-check"
    ]
  }
}
```
