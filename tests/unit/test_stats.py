"""pass^k + CIs + discrimination + regression (pure maths, no API)."""

from assay.stats import discriminates, pass_caret_k, regression, wilson


def test_pass_caret_k_basic():
    pk = pass_caret_k([True, True, True, False, True], max_ci_halfwidth=0.5)
    assert pk.n == 5 and pk.passed == 4
    assert abs(pk.pass_caret_k - 0.8) < 1e-9
    assert pk.wilson.lo < 0.8 < pk.wilson.hi


def test_all_pass_and_all_fail_endpoints():
    allp = pass_caret_k([True] * 10)
    assert allp.pass_caret_k == 1.0 and allp.clopper_pearson.hi == 1.0
    allf = pass_caret_k([False] * 10)
    assert allf.pass_caret_k == 0.0 and allf.clopper_pearson.lo == 0.0


def test_underpowered_flag_small_n():
    assert pass_caret_k([True, True, False]).underpowered is True  # n<5


def test_null_baseline_discrimination():
    real = pass_caret_k([True] * 20)
    null = pass_caret_k([False] * 20)
    d = discriminates(real, null)
    assert d.discriminative is True

    # A fixture a null component passes is non-discriminative (PROJECT §8.5).
    gameable_null = pass_caret_k([True] * 18 + [False] * 2)
    d2 = discriminates(real, gameable_null)
    assert d2.discriminative is False
    assert "gameable" in d2.reason or "overlap" in d2.reason


def test_regression_requires_disjoint_ci_not_point_drop():
    base = pass_caret_k([True] * 18 + [False] * 2, alpha=0.05)
    tiny_drop = pass_caret_k([True] * 17 + [False] * 3, alpha=0.05)
    assert regression(base, tiny_drop, same_runtime=True).regressed is False  # noise

    collapse = pass_caret_k([False] * 20, alpha=0.05)
    assert regression(base, collapse, same_runtime=True).regressed is True

    # Runtime change invalidates the baseline — never reported as regression.
    assert regression(base, collapse, same_runtime=False).regressed is False


def test_wilson_bounds_sane():
    ci = wilson(7, 10)
    assert 0.0 <= ci.lo < ci.hi <= 1.0
