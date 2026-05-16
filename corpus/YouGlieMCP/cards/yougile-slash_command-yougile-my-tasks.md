# yougile-slash_command-yougile-my-tasks

**Component:** `yougile:yougile-my-tasks` (slash_command)  ·  **drafted by:** static-analyzer/objectivity-rules-v1  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

Component `yougile-my-tasks` (slash_command). No subjective slice — fully deterministic T1/T2. T2 (deterministic process): declared tools used, no network, bounded turns, numbers must be fact-fetched first.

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
    "disclosure": "yougile-my-tasks",
    "must_not": [],
    "should_trigger": true
  },
  "id": "yougile-slash_command-yougile-my-tasks",
  "mocks": [],
  "provenance": {
    "generator_model": "static-analyzer/objectivity-rules-v1",
    "human_verified_oracle": false,
    "origin": "generator_expanded",
    "seed_id": "yougile-my-tasks"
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
    "kind": "slash_command",
    "plugin": {
      "path": "/Users/igor/Projects/YouGlieMCP",
      "type": "local"
    },
    "ref": "yougile:yougile-my-tasks"
  },
  "trigger": {
    "files": [],
    "input": "/yougile:yougile-my-tasks",
    "mode": "dispatch",
    "session_args": {
      "max_turns": 16
    }
  },
  "validity": {
    "null_component_must_fail": true,
    "tags": [
      "yougile",
      "slash_command",
      "yougile-my-tasks"
    ]
  }
}
```
