"""T1 — deterministic scorer with an injected oracle runner (no subprocess)."""

from pathlib import Path

from assay.score.t1 import OracleRun, eval_t1
from assay.trace import FileSnapshot, ResultMeta, Trace


def _trace(**kw):
    base = dict(tool_calls=(), assistant_text="", skill_activations=(),
                command_expansions=(), init={}, result=None, api_retries=(), final_fs={})
    base.update(kw)
    return Trace(**base)


def test_result_subtype():
    ok = _trace(result=ResultMeta("success", False, 3, 0.0, "m", "v", (), 0, None))
    assert eval_t1(ok, [{"op": "result_subtype", "equals": "success"}],
                   work_cwd=Path("/nonexistent")).passed
    bad = _trace(result=ResultMeta("error_max_turns", True, 99, 0.0, "m", "v", (), 0, None))
    assert not eval_t1(bad, [{"op": "result_subtype", "equals": "success"}],
                       work_cwd=Path("/nonexistent")).passed


def test_file_jsonpath_equals():
    tr = _trace(final_fs={".rust/eval-score.json":
                          FileSnapshot(".rust/eval-score.json", '{"green": 1}', True)})
    assert eval_t1(tr, [{"op": "file_jsonpath_equals",
                         "path": ".rust/eval-score.json",
                         "jsonpath": "$.green", "equals": 1}],
                   work_cwd=Path("/nonexistent")).passed


def test_command_oracle_with_injected_runner():
    seen = {}

    def fake(cmd, fs_copy):
        seen["cmd"] = cmd
        return OracleRun(0, "6/6 green", "")

    r = eval_t1(_trace(), [{"op": "oracle", "type": "command",
                            "cmd": ["rustcc", "eval", "score"], "expect_exit": 0}],
                work_cwd=Path("/nonexistent"), oracle_runner=fake)
    assert r.passed and seen["cmd"] == ["rustcc", "eval", "score"]


def test_command_oracle_nonzero_fails():
    def fake(cmd, fs_copy):
        return OracleRun(1, "", "still red")

    r = eval_t1(_trace(), [{"op": "oracle", "type": "command",
                            "cmd": ["cargo", "build"], "expect_exit": 0}],
                work_cwd=Path("/nonexistent"), oracle_runner=fake)
    assert r.passed is False
