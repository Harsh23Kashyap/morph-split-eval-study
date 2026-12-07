"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


FIELDS = ("eval_f1", "new_test_f1", "eval_unseen_rate", "new_test_unseen_rate", "reweighted_eval", "raw_abs_error", "reweighted_abs_error")


def project_draws(draws):
    out = []
    for d in draws:
        r, a = d["strategies"]["random"], d["strategies"]["adversarial"]
        out.append({
            "seed": d["draw_seed"],
            "new_test_n": d["new_test_n"],
            "random": {k: r[k] for k in FIELDS},
            "adversarial": {k: a[k] for k in FIELDS},
            "d": a["reweighted_abs_error"] - r["raw_abs_error"],
        })
    return out


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    analysis = json.load(open(os.path.join(PKG, "results", "extension", "analysis.json")))
    data["summary"] = {k: analysis[k] for k in ("n", "n_dropped", "mean_diff", "ci95", "margin", "verdict")}
    data["draws"] = project_draws(json.load(open(os.path.join(PKG, "results", "extension", "draws.json")))["draws"])
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
