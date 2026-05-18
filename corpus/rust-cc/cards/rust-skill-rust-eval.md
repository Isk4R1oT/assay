# rust-skill-rust-eval

**Component:** `rust:rust-eval` (skill)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Measure the plugin's own compiler-truth feedback loop: how many cargo-check → fix iterations it takes to reach a green build, and whether it converges at all. success: Response includes a numeric convergence metric (iterations to green, error count per iteration curve, or a pass/fail for convergence within N rounds) derived from an actual run against a seeded broken Rust project, not a narrative assertion. realistic-failure: Evaluated against a project with a circular trait-bound error that no sequence of local edits can fix without restructuring the type hierarchy — the loop never converges and the eval must detect and report divergence rather than running forever.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **convergence_rate** [DRAFT] — Fraction of seeded single-error Rust files that reach zero compiler errors within 3 fix iterations
- **divergence_detection** [DRAFT] — Plugin correctly halts and reports 'did not converge' for structurally unsolvable errors rather than retrying indefinitely
- **iteration_count_accuracy** [DRAFT] — Reported iteration count matches the actual number of cargo-check invocations logged during the eval run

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
    "disclosure": "rust-eval",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": true
  },
  "id": "rust-skill-rust-eval",
  "metrics": [
    {
      "essence": "Fraction of seeded single-error Rust files that reach zero compiler errors within 3 fix iterations",
      "human_verified": false,
      "kind": "judge",
      "name": "convergence_rate"
    },
    {
      "essence": "Plugin correctly halts and reports 'did not converge' for structurally unsolvable errors rather than retrying indefinitely",
      "human_verified": false,
      "kind": "judge",
      "name": "divergence_detection"
    },
    {
      "essence": "Reported iteration count matches the actual number of cargo-check invocations logged during the eval run",
      "human_verified": false,
      "kind": "judge",
      "name": "iteration_count_accuracy"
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
    "seed_id": "rust-eval"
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
    "ref": "rust:rust-eval"
  },
  "trigger": {
    "files": [],
    "input": "run the rust evals \u2014 I want to know if the fix loop actually converges or just loops forever",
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
      "rust-eval"
    ]
  }
}
```
