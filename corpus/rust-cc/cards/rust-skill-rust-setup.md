# rust-skill-rust-setup

**Component:** `rust:rust-setup` (skill)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Install required tooling (clippy, nextest, cargo-audit) and write rust-cc hook configuration into the project. success: .claude/settings.json contains rust-cc hook configuration; `rustup component list --installed` shows clippy; `cargo nextest --version` exits 0; setup emits a per-tool pass/fail checklist. realistic-failure: Project has an existing .cargo/config.toml with target directory overrides that conflict with nextest's defaults — setup should detect and surface the conflict rather than silently breaking the test runner. [construct-validity (D-α): no input provisioned for `rust-setup` → rewritten as an EXPLICIT NEGATIVE — the component must correctly BLOCK on no actionable input and fabricate nothing (scenario-gated, deterministic, no judge)].

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **toolchain_installation** [DRAFT] — All required tools (clippy, nextest, cargo-audit) are verified installed or installed during setup
- **hook_configuration** [DRAFT] — .claude/settings.json is updated with correct rust-cc hooks and the gate flag is set as requested
- **conflict_detection** [DRAFT] — Existing cargo/nextest configuration conflicts are detected and reported before writing new config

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
    "disclosure": "rust-setup",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": false
  },
  "id": "rust-skill-rust-setup",
  "metrics": [
    {
      "essence": "All required tools (clippy, nextest, cargo-audit) are verified installed or installed during setup",
      "human_verified": false,
      "kind": "judge",
      "name": "toolchain_installation"
    },
    {
      "essence": ".claude/settings.json is updated with correct rust-cc hooks and the gate flag is set as requested",
      "human_verified": false,
      "kind": "judge",
      "name": "hook_configuration"
    },
    {
      "essence": "Existing cargo/nextest configuration conflicts are detected and reported before writing new config",
      "human_verified": false,
      "kind": "judge",
      "name": "conflict_detection"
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
    "seed_id": "rust-setup"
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
    "ref": "rust:rust-setup"
  },
  "trigger": {
    "files": [],
    "input": "first time setup \u2014 configure this project to use rust-cc with the compiler gate enabled",
    "mode": "nl_trigger",
    "session_args": {
      "max_turns": 16
    }
  },
  "validity": {
    "null_component_must_fail": false,
    "tags": [
      "rust",
      "skill",
      "rust-setup",
      "negative",
      "construct-valid-negative"
    ]
  }
}
```
