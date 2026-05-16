# yougile-whole-plugin-flow

**Component:** `yougile` (plugin_flow)  ·  **drafted by:** static-analyzer/objectivity-rules-v1  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

Whole-plugin multi-step flow in one session — the artifact single-turn evals do not have.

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
        "name_glob": "*",
        "op": "tool_called"
      },
      {
        "name_glob": "WebFetch",
        "op": "tool_not_called"
      },
      {
        "n": 24,
        "op": "max_turns"
      }
    ]
  },
  "expected_regime": {
    "disclosure": "__flow__",
    "must_not": [],
    "should_trigger": true
  },
  "flow": {
    "steps": [
      {
        "input": "I need to yougile create for this project. Do not make real network calls.",
        "mode": "nl_trigger"
      },
      {
        "input": "I need to yougile move for this project. Do not make real network calls.",
        "mode": "nl_trigger"
      },
      {
        "input": "I need to yougile my tasks for this project. Do not make real network calls.",
        "mode": "nl_trigger"
      }
    ]
  },
  "id": "yougile-whole-plugin-flow",
  "mocks": [],
  "provenance": {
    "generator_model": "static-analyzer/objectivity-rules-v1",
    "human_verified_oracle": false,
    "origin": "generator_expanded",
    "seed_id": "__flow__"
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
    "kind": "plugin_flow",
    "plugin": {
      "path": "/Users/igor/Projects/YouGlieMCP",
      "type": "local"
    },
    "ref": "yougile"
  },
  "validity": {
    "null_component_must_fail": true,
    "tags": [
      "yougile",
      "plugin_flow",
      "whole-plugin"
    ]
  }
}
```
