# yougile-skill-yougile-update

**Component:** `yougile:yougile-update` (skill)  ·  **drafted by:** claude-haiku-4-5  ·  **trust if shipped:** DRAFT (subjective/agent-proposed — until stratified review)

## Why these checks (objectivity classification)

[generator=claude-haiku-4-5; same-family — directional only (claude-only; never REFERENCE)] The task in Yougile reflects the new deadline and Sarah as the assignee.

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
    "disclosure": "yougile-update",
    "must_not": [],
    "should_trigger": true
  },
  "id": "yougile-skill-yougile-update",
  "mocks": [],
  "provenance": {
    "generator_model": "claude-haiku-4-5",
    "human_verified_oracle": false,
    "origin": "generator_expanded",
    "seed_id": "yougile-update"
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
      "path": "/Users/igor/Projects/YouGlieMCP",
      "type": "local"
    },
    "ref": "yougile:yougile-update"
  },
  "trigger": {
    "files": [],
    "input": "Update the 'Code review' task: change deadline to June 1st and assign to Sarah",
    "mode": "nl_trigger",
    "session_args": {
      "max_turns": 16
    }
  },
  "validity": {
    "null_component_must_fail": true,
    "tags": [
      "yougile",
      "skill",
      "yougile-update"
    ]
  }
}
```
