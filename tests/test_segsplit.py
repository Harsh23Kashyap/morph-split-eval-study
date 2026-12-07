import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import segsplit  # noqa: E402
import analyze_extension  # noqa: E402

TOY = [("diasuransikan", ("di", "asuransi", "kan")), ("resminya", ("resmi", "nya")), ("kurs", ("kurs",)),
       ("dimakan", ("di", "makan")), ("makanan", ("makan", "an")), ("resmi", ("resmi",)),
       ("asuransinya", ("asuransi", "nya")), ("dimakannya", ("di", "makan", "nya"))] * 3


def test_bmes_roundtrip():
    labels = segsplit.bmes(("di", "a", "kan"))
    assert labels == ["START", "B", "E", "S", "B", "M", "E", "END"]
    assert segsplit.labels_to_segments("diakan", labels) == ["di", "a", "kan"]


def test_f1():
    assert segsplit.morpheme_f1([("ab", "c")], [("ab", "c")]) == 1.0
    assert segsplit.morpheme_f1([("ab", "c")], [("abc",)]) == 0.0
    assert abs(segsplit.morpheme_f1([("a", "b")], [("a", "b")]) - 1.0) < 1e-9


def test_splits_partition_and_sizes():
    for strat in ("random", "adversarial", "holdout"):
        tr, te, _ = segsplit.split(TOY, strat, 0.25, 3)
        assert len(tr) + len(te) == len(TOY)
        assert sorted(tr + te) == sorted(TOY)


def test_adversarial_not_below_start():
    _, _, info = segsplit.adversarial_split(TOY, 0.25, 1, proposals=200)
    assert info["tv_end"] >= info["tv_start"]


def test_holdout_unseen():
    tr, te = segsplit.holdout_split(TOY, 0.25, 0)
    assert segsplit.unseen_rate(te, tr) > 0


def test_analysis_verdicts():
    def draw(rw, raw_r, raw_h):
        return {"strategies": {"adversarial": {"reweighted_abs_error": rw, "raw_abs_error": raw_h,
                                               "eval_unseen_rate": 0.5, "new_test_unseen_rate": 0.4},
                               "holdout": {"raw_abs_error": raw_h}, "random": {"raw_abs_error": raw_r}}}
    good = [draw(0.01 + 0.001 * (i % 3), 0.01, 0.2) for i in range(30)]
    res = analyze_extension.analyze(good)
    assert res["verdict"] == "supported" and res["mechanism_pass"]
    bad = [draw(0.10 + 0.001 * (i % 3), 0.01, 0.2) for i in range(30)]
    assert analyze_extension.analyze(bad)["verdict"] == "not supported"


def test_runner_refuses_without_seal(tmp_path, monkeypatch):
    import run_extension
    monkeypatch.setattr(run_extension, "PKG", str(tmp_path))
    try:
        run_extension.main()
    except (SystemExit, FileNotFoundError):
        return
    raise AssertionError("runner started without a seal")
