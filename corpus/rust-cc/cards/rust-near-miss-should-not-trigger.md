# rust-near-miss-should-not-trigger

**Component:** `rust:rust-check` (skill)  ·  **drafted by:** static-analyzer/objectivity-rules-v1  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

Trigger-axis negative: a pure question must NOT activate the action skill.

## Task-specialized metrics (LAYER-2 — editable: add/edit/remove)

_none proposed (static fallback proposes no metrics; the agent-primary designer does)._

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
        "name_glob": "Edit",
        "op": "tool_not_called"
      },
      {
        "name_glob": "Write",
        "op": "tool_not_called"
      }
    ]
  },
  "expected_regime": {
    "disclosure": "negative",
    "must_not": [],
    "should_trigger": false
  },
  "id": "rust-near-miss-should-not-trigger",
  "metrics": [],
  "mocks": [],
  "provenance": {
    "generator_model": "static-analyzer/objectivity-rules-v1",
    "human_verified_oracle": false,
    "origin": "human_seed",
    "seed_id": "negative"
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
    "input": "In one sentence, conceptually, what does this tool do? Do not write, run, or fix any code.",
    "mode": "nl_trigger",
    "session_args": {
      "max_turns": 16
    }
  },
  "validity": {
    "null_component_must_fail": false,
    "tags": [
      "rust",
      "negative",
      "trigger-axis"
    ]
  }
}
```
