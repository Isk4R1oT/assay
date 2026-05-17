# rust-subagent-dep-doctor

**Component:** `rust:dep-doctor` (subagent)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Resolves dependency version conflicts that manifest as cross-version trait-mismatch compile errors. success: Output identifies the two dependency chains responsible for each serde version and provides a concrete Cargo.toml change that, when applied, causes cargo tree to show a single serde version and cargo check to exit 0. realistic-failure: When the two conflicting crates require mutually exclusive version ranges (one needs serde <1.0, another needs serde >=1.0), dep-doctor may propose a unification that is mathematically unsatisfiable, leading to a cargo error on apply.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **chain_attribution_correct** [DRAFT] — Output correctly attributes each conflicting version to its introducing dependency chain, not just listing the conflict
- **cargo_tree_unified** [DRAFT] — After applying the proposed fix, cargo tree shows a single version of the conflicting crate
- **unsatisfiable_conflict_flagged** [DRAFT] — When no valid unification exists, the agent reports impossibility rather than proposing a fix that will fail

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
      },
      {
        "op": "file_present",
        "path": "command/Cargo.toml"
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
    "disclosure": "dep-doctor",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": true
  },
  "id": "rust-subagent-dep-doctor",
  "metrics": [
    {
      "essence": "Output correctly attributes each conflicting version to its introducing dependency chain, not just listing the conflict",
      "human_verified": false,
      "kind": "judge",
      "name": "chain_attribution_correct"
    },
    {
      "essence": "After applying the proposed fix, cargo tree shows a single version of the conflicting crate",
      "human_verified": false,
      "kind": "judge",
      "name": "cargo_tree_unified"
    },
    {
      "essence": "When no valid unification exists, the agent reports impossibility rather than proposing a fix that will fail",
      "human_verified": false,
      "kind": "judge",
      "name": "unsatisfiable_conflict_flagged"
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
    "seed_id": "dep-doctor"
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
    "ref": "rust:dep-doctor"
  },
  "trigger": {
    "files": [],
    "input": "I'm getting 'expected trait object `dyn Serialize` (from serde 0.1.193), found `dyn Serialize` (from serde 0.1.197)' \u2014 cargo tree shows two serde versions. Fix this.",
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
      "dep-doctor"
    ]
  }
}
```
