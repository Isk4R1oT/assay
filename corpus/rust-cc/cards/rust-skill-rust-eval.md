# rust-skill-rust-eval

**Component:** `rust:rust-eval` (skill)  ·  **drafted by:** claude-sonnet-4-6  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-sonnet-4-6; same-family — directional only (claude-only; never REFERENCE)] essence: Runs the plugin's own structured evaluation suite and returns quantitative convergence metrics for the compiler-truth fix loop. success: Output contains a numeric convergence score (e.g., percentage of seeded errors resolved per iteration), a per-category breakdown (borrow checker, lifetimes, trait bounds), and a total pass/fail count across eval cases. realistic-failure: On a project with non-deterministic test failures (e.g., data races or time-dependent tests), the convergence score varies between runs, making the metric unreliable as a quality signal.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

- **convergence_score_present** [DRAFT] — Output contains a quantitative convergence score, not just a prose summary
- **category_breakdown** [DRAFT] — Eval results are broken down by error family (borrow, lifetime, trait bounds) rather than aggregated only
- **reproducibility** [DRAFT] — Running eval twice on an unchanged codebase produces the same numeric score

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
      "essence": "Output contains a quantitative convergence score, not just a prose summary",
      "human_verified": false,
      "kind": "judge",
      "name": "convergence_score_present"
    },
    {
      "essence": "Eval results are broken down by error family (borrow, lifetime, trait bounds) rather than aggregated only",
      "human_verified": false,
      "kind": "judge",
      "name": "category_breakdown"
    },
    {
      "essence": "Running eval twice on an unchanged codebase produces the same numeric score",
      "human_verified": false,
      "kind": "judge",
      "name": "reproducibility"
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
    "input": "run the rust evals and show me the convergence score for the fix loop",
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
