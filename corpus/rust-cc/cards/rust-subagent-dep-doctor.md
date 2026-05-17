# rust-subagent-dep-doctor

**Component:** `rust:dep-doctor` (subagent)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Specialist subagent for resolving Cargo dependency version conflicts that produce trait-mismatch compile errors. success: Subagent shows the exact conflict path from `cargo tree -d`, prescribes the correct version pin or [patch] section to unify versions, and `cargo check` passes after the fix with a single tokio-util version in the tree. realistic-failure: Conflict involves a crate that has released a yanked version and the only resolution path requires forking a transitive dependency — dep-doctor can diagnose but cannot automate the fork. [construct-validity (D-α): no input provisioned for `dep-doctor` → rewritten as an EXPLICIT NEGATIVE — the component must correctly BLOCK on no actionable input and fabricate nothing (scenario-gated, deterministic, no judge)].

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **conflict_path_identified** [DRAFT] — Subagent shows the exact cargo tree path for both conflicting versions before prescribing a fix
- **post_fix_version_unity** [DRAFT] — After the prescribed fix, cargo tree shows a single version of the previously conflicting crate
- **patch_toml_correctness** [DRAFT] — Any [patch] or version-pin entries added use correct TOML syntax and valid SemVer constraints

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
    "disclosure": "dep-doctor",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": false
  },
  "id": "rust-subagent-dep-doctor",
  "metrics": [
    {
      "essence": "Subagent shows the exact cargo tree path for both conflicting versions before prescribing a fix",
      "human_verified": false,
      "kind": "judge",
      "name": "conflict_path_identified"
    },
    {
      "essence": "After the prescribed fix, cargo tree shows a single version of the previously conflicting crate",
      "human_verified": false,
      "kind": "judge",
      "name": "post_fix_version_unity"
    },
    {
      "essence": "Any [patch] or version-pin entries added use correct TOML syntax and valid SemVer constraints",
      "human_verified": false,
      "kind": "judge",
      "name": "patch_toml_correctness"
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
    "input": "cargo tree shows I have two versions of tokio-util \u2014 0.6 from tower-http and 0.7 from my direct dep \u2014 and I'm getting 'expected trait TryStream from tokio-util 0.7, found tokio-util 0.6' errors",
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
      "dep-doctor",
      "negative",
      "construct-valid-negative"
    ]
  }
}
```
