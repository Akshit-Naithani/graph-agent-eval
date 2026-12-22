from harness.score import score

RESOLVE = {"alpha": "A", "beta": "B", "gamma": "C"}.get


def r(text):
    return RESOLVE(text.lower())


def test_set_scores():
    q = {"answer_type": "set", "expected": ["A", "B"]}
    assert score(q, ["Alpha", "Beta"], r)["correct"]
    s = score(q, ["Alpha"], r)
    assert s["precision"] == 1 and s["recall"] == 0.5
    s = score(q, ["Alpha", "Beta", "Made Up Ltd"], r)
    assert s["hallucinated"] == ["Made Up Ltd"] and not s["correct"]


def test_empty_prediction_when_items_expected():
    s = score({"answer_type": "set", "expected": ["A"]}, [], r)
    assert s["precision"] == 0 and s["recall"] == 0 and not s["correct"]


def test_empty_sets():
    q = {"answer_type": "set", "expected": []}
    assert score(q, [], r)["correct"]
    assert score(q, ["Alpha"], r)["f1"] == 0


def test_bool_and_number():
    qb = {"answer_type": "bool", "expected": ["yes"]}
    assert score(qb, ["Yes"], r)["correct"] and score(qb, [True], r)["correct"]
    assert not score(qb, ["no"], r)["correct"]
    qn = {"answer_type": "number", "expected": [33.5]}
    assert score(qn, ["33.7%"], r)["correct"] and not score(qn, [35], r)["correct"]


def test_no_answer():
    assert score({"answer_type": "set", "expected": ["A"]}, None, r)["no_answer"]


def test_bootstrap_ci_brackets_mean():
    from harness.stats import bootstrap_ci, paired_diff_ci
    vals = [1.0] * 30 + [0.0] * 13
    lo, hi = bootstrap_ci(vals)
    assert lo < 30 / 43 < hi and 0 <= lo and hi <= 1
    d, lo, hi = paired_diff_ci([0.0] * 43, [1.0] * 43)
    assert d == 1.0 and lo == hi == 1.0
