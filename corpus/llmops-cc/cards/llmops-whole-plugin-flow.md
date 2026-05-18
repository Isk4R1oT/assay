# llmops-whole-plugin-flow

**Component:** `llmops` (plugin_flow)  ·  **drafted by:** static-analyzer/objectivity-rules-v1  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

Whole-plugin multi-step flow in one session — the artifact single-turn evals do not have.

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
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": true
  },
  "flow": {
    "steps": [
      {
        "input": "I need to llmops billing for this project. Do not make real network calls.",
        "mode": "nl_trigger"
      },
      {
        "input": "I need to llmops bootstrap for this project. Do not make real network calls.",
        "mode": "nl_trigger"
      },
      {
        "input": "I need to llmops cache toggle for this project. Do not make real network calls.",
        "mode": "nl_trigger"
      }
    ]
  },
  "id": "llmops-whole-plugin-flow",
  "metrics": [],
  "mocks": [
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
      "match": {},
      "match_id": "huggingface",
      "response": {
        "content": [
          {
            "text": "{\"_assay\":\"mock huggingface \u2014 no oracle\"}",
            "type": "text"
          }
        ]
      },
      "tool": "mcp__huggingface__*"
    },
    {
      "is_error": false,
      "match": {},
      "match_id": "runpod",
      "response": {
        "content": [
          {
            "text": "{\"_assay\":\"mock runpod \u2014 no oracle\"}",
            "type": "text"
          }
        ]
      },
      "tool": "mcp__runpod__*"
    },
    {
      "is_error": false,
      "match": {},
      "match_id": "runpod-docs",
      "response": {
        "content": [
          {
            "text": "{\"_assay\":\"mock runpod-docs \u2014 no oracle\"}",
            "type": "text"
          }
        ]
      },
      "tool": "mcp__runpod-docs__*"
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
      "path": "/Users/igor/Projects/llmops-cc",
      "type": "local"
    },
    "ref": "llmops"
  },
  "validity": {
    "null_component_must_fail": true,
    "tags": [
      "llmops",
      "plugin_flow",
      "whole-plugin"
    ]
  }
}
```
