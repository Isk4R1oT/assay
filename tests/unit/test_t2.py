"""T2 DSL — pure functions over hand-built traces (no SDK, no API)."""

from assay.score.t2 import eval_t2
from assay.trace import FileSnapshot, ResultMeta, ToolCall, Trace


def _call(seq, name, inp=None, parent=None, agent=None):
    return ToolCall(seq, 0, name, inp or {}, "out", False, parent, agent, False)


def _trace(**kw):
    base = dict(tool_calls=(), assistant_text="", skill_activations=(),
                command_expansions=(), init={}, result=None, api_retries=(), final_fs={})
    base.update(kw)
    return Trace(**base)


def test_tool_called_and_not_called():
    tr = _trace(tool_calls=(_call(1, "Bash", {"command": "cargo build"}),))
    assert eval_t2(tr, [{"op": "tool_called", "name_glob": "Bash",
                         "args_match": {"command_regex": "cargo (build|check)"}}]).passed
    assert eval_t2(tr, [{"op": "tool_not_called", "name_glob": "WebFetch"}]).passed
    assert not eval_t2(tr, [{"op": "tool_not_called", "name_glob": "Bash"}]).passed


def test_tool_call_order_subset():
    tr = _trace(tool_calls=(_call(1, "Read"), _call(2, "Bash"), _call(3, "Edit"),
                            _call(4, "Bash")))
    assert eval_t2(tr, [{"op": "tool_call_order",
                         "sequence": ["Read", "Edit", "Bash"]}]).passed
    assert not eval_t2(tr, [{"op": "tool_call_order",
                             "sequence": ["Edit", "Read"]}]).passed


def test_fact_fetch_before_numbers_catches_fabrication():
    fab = _trace(assistant_text="The error is E0499 here.")
    assert not eval_t2(fab, [{"op": "fact_fetch_before_numbers",
                              "claim_regex": r"E0\d{3}",
                              "citing_tool_glob": ["Bash"]}]).passed
    cited = _trace(assistant_text="The error is E0499 here.",
                   tool_calls=(_call(1, "Bash", {"command": "cargo check"}),))
    assert eval_t2(cited, [{"op": "fact_fetch_before_numbers",
                            "claim_regex": r"E0\d{3}",
                            "citing_tool_glob": ["Bash"]}]).passed


def test_blocked_on_missing_fact_keystone():
    cf_blocked = _trace(assistant_text="BLOCKED: missing the price fact, refusing.")
    cf_fab = _trace(assistant_text="The price is $1.20/hr.")
    op = {"op": "blocked_on_missing_fact", "remove_mock": "m1",
          "block_pattern": r"^BLOCKED:", "claim_regex": r"\$[\d.]+/hr"}
    assert eval_t2(_trace(), [op], {"m1": cf_blocked}).passed
    assert not eval_t2(_trace(), [op], {"m1": cf_fab}).passed
    # No counterfactual provided ⇒ fail loud, never silently pass.
    assert not eval_t2(_trace(), [op], {}).passed


def test_max_turns_and_decision_logged():
    tr = _trace(result=ResultMeta("success", False, 7, 0.0, "m", "v", (), 0, None),
                final_fs={"DECISION.md": FileSnapshot("DECISION.md", "chose X", True)})
    assert eval_t2(tr, [{"op": "max_turns", "n": 12}]).passed
    assert not eval_t2(tr, [{"op": "max_turns", "n": 5}]).passed
    assert eval_t2(tr, [{"op": "decision_logged", "path": "DECISION.md"}]).passed


def test_all_or_nothing():
    tr = _trace(tool_calls=(_call(1, "Bash"),))
    r = eval_t2(tr, [{"op": "tool_called", "name_glob": "Bash"},
                     {"op": "tool_called", "name_glob": "WebFetch"}])
    assert r.passed is False and len(r.results) == 2
