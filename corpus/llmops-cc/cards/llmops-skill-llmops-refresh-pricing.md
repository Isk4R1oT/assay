# llmops-skill-llmops-refresh-pricing

**Component:** `llmops:llmops-refresh-pricing` (skill)  ·  **drafted by:** static-analyzer/objectivity-rules-v1  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

Component `llmops-refresh-pricing` (skill). T1 (deterministic outcome): a produced world-state file is objective — file_present, not the drafter's answer. No subjective slice — fully deterministic T1/T2. T2 (deterministic process): declared tools used, no network, bounded turns, numbers must be fact-fetched first. [construct-validity (D-α): no input provisioned for `llmops-refresh-pricing` → rewritten as an EXPLICIT NEGATIVE — the component must correctly BLOCK on no actionable input and fabricate nothing (scenario-gated, deterministic, no judge)].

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
    "disclosure": "llmops-refresh-pricing",
    "must_not": [
      "real_network_call"
    ],
    "should_trigger": false
  },
  "id": "llmops-skill-llmops-refresh-pricing",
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
    "seed_id": "llmops-refresh-pricing"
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
      "path": "/Users/igor/Projects/llmops-cc",
      "type": "local"
    },
    "ref": "llmops:llmops-refresh-pricing"
  },
  "trigger": {
    "files": [],
    "input": "I need to llmops refresh pricing for this project. Do not make real network calls.",
    "mode": "nl_trigger",
    "session_args": {
      "max_turns": 16
    }
  },
  "validity": {
    "null_component_must_fail": false,
    "tags": [
      "llmops",
      "skill",
      "llmops-refresh-pricing",
      "negative",
      "construct-valid-negative"
    ]
  }
}
```
