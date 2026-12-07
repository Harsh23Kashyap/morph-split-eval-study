"""CRF morphological segmentation under random and adversarial data splits.

Reimplements the CRF branch described in Liu and Dorr (NAACL 2024), Sections 3.2 to 3.4.
The paper names Wasserstein distance between morpheme distributions but gives no search
procedure, so adversarial partitions here come from a seeded swap hill climb that maximizes
total variation distance, which equals the 1-Wasserstein distance under the discrete metric
on morpheme labels.
"""
import glob
import os
import random

import numpy as np
import pycrfsuite

NGRAM = 4
CRF_PARAMS = {"c1": 0.1, "c2": 0.01, "max_iterations": 100}


def load_surface(data_dir):
    """Word types whose segments concatenate back to the word (surface segmentation)."""
    seen = {}
    for path in sorted(glob.glob(os.path.join(data_dir, "*"))):
        with open(path, encoding="utf8") as f:
            for line in f:
                parts = line.rstrip("\n").split("\t")
                if len(parts) == 3:
                    seen.setdefault(parts[0], parts[2].split())
    return sorted((w, tuple(s)) for w, s in seen.items() if "".join(s) == w)


def bmes(segments):
    labels = ["START"]
    for m in segments:
        labels += ["S"] if len(m) == 1 else ["B"] + ["M"] * (len(m) - 2) + ["E"]
    return labels + ["END"]


def features(word):
    chars = ["<"] + list(word) + [">"]
    out = []
    for i in range(len(chars)):
        f = ["bias", "c=" + chars[i]]
        for n in range(1, NGRAM + 1):
            if i - n + 1 >= 0:
                f.append("L%d=%s" % (n, "".join(chars[i - n + 1:i + 1])))
            if i + n <= len(chars):
                f.append("R%d=%s" % (n, "".join(chars[i:i + n])))
        out.append(f)
    return out


def labels_to_segments(word, labels):
    segs, cur = [], ""
    for ch, lab in zip(word, labels[1:-1]):
        if lab in ("B", "S") and cur:
            segs.append(cur)
            cur = ""
        cur += ch
        if lab in ("E", "S"):
            segs.append(cur)
            cur = ""
    if cur:
        segs.append(cur)
    return segs


def spans(segments):
    out, start = set(), 0
    for m in segments:
        out.add((start, start + len(m)))
        start += len(m)
    return out


def morpheme_f1(gold, pred):
    """Micro F1 over morpheme spans, pooled across words."""
    tp = n_gold = n_pred = 0
    for g, p in zip(gold, pred):
        gs, ps = spans(g), spans(p)
        tp += len(gs & ps)
        n_gold += len(gs)
        n_pred += len(ps)
    if tp == 0:
        return 0.0
    prec, rec = tp / n_pred, tp / n_gold
    return 2 * prec * rec / (prec + rec)


def train_crf(items, model_path):
    trainer = pycrfsuite.Trainer(verbose=False)
    for word, segs in items:
        trainer.append(features(word), bmes(segs))
    trainer.set_params(CRF_PARAMS)
    trainer.train(model_path)
    tagger = pycrfsuite.Tagger()
    tagger.open(model_path)
    return tagger


def predict(tagger, words):
    return [labels_to_segments(w, tagger.tag(features(w))) for w in words]


def random_split(items, test_frac, seed):
    idx = list(range(len(items)))
    random.Random(seed).shuffle(idx)
    k = int(round(test_frac * len(items)))
    test = set(idx[:k])
    return [items[i] for i in idx[k:]], [items[i] for i in sorted(test)]


def _matrix(items):
    vocab = sorted({m for _, s in items for m in s})
    pos = {m: j for j, m in enumerate(vocab)}
    rows = np.zeros((len(items), len(vocab)))
    for i, (_, s) in enumerate(items):
        for m in s:
            rows[i, pos[m]] += 1
    return rows


def tv_distance(a, b):
    return 0.5 * float(np.abs(a / a.sum() - b / b.sum()).sum())


def adversarial_split(items, test_frac, seed, proposals=3000):
    """Swap hill climb on total variation distance between train and test morpheme counts."""
    rng = random.Random(seed)
    rows = _matrix(items)
    idx = list(range(len(items)))
    rng.shuffle(idx)
    k = int(round(test_frac * len(items)))
    test, train = idx[:k], idx[k:]
    a, b = rows[train].sum(0), rows[test].sum(0)
    best = tv_distance(a, b)
    start = best
    for _ in range(proposals):
        i, j = rng.randrange(len(test)), rng.randrange(len(train))
        ti, tj = test[i], train[j]
        a2 = a - rows[tj] + rows[ti]
        b2 = b - rows[ti] + rows[tj]
        d = tv_distance(a2, b2)
        if d > best:
            best, a, b = d, a2, b2
            test[i], train[j] = tj, ti
    return [items[t] for t in sorted(train)], [items[t] for t in sorted(test)], {"tv_start": start, "tv_end": best}


def split(items, strategy, test_frac, seed):
    if strategy == "random":
        tr, te = random_split(items, test_frac, seed)
        rows_tr, rows_te = _counts(tr, te)
        return tr, te, {"tv_end": tv_distance(rows_tr, rows_te)}
    if strategy == "adversarial":
        return adversarial_split(items, test_frac, seed)
    if strategy == "holdout":
        tr, te = holdout_split(items, test_frac, seed)
        rows_tr, rows_te = _counts(tr, te)
        return tr, te, {"tv_end": tv_distance(rows_tr, rows_te)}
    raise ValueError(strategy)


def holdout_split(items, test_frac, seed):
    """Hold out whole morpheme types: test takes every word containing a held-out morpheme until full."""
    rng = random.Random(seed)
    k = int(round(test_frac * len(items)))
    by_morpheme = {}
    for i, (_, s) in enumerate(items):
        for m in set(s):
            by_morpheme.setdefault(m, []).append(i)
    order = sorted(by_morpheme)
    rng.shuffle(order)
    test = set()
    for m in order:
        new = [i for i in by_morpheme[m] if i not in test]
        if len(test) + len(new) > k:
            continue
        test.update(new)
        if len(test) == k:
            break
    train = [items[i] for i in range(len(items)) if i not in test]
    return train, [items[i] for i in sorted(test)]


def _counts(tr, te):
    rows = _matrix(tr + te)
    return rows[:len(tr)].sum(0), rows[len(tr):].sum(0)


def unseen_rate(test_items, train_items):
    vocab = {m for _, s in train_items for m in s}
    return sum(any(m not in vocab for m in s) for _, s in test_items) / len(test_items)


def seen_subset(test_items, *train_sets):
    vocabs = [{m for _, s in t for m in s} for t in train_sets]
    return [it for it in test_items if all(all(m in v for m in it[1]) for v in vocabs)]


def run_cell(items, new_test_frac, draw_seed, split_seed, workdir, new_test_strategy="adversarial",
             strategies=("random", "adversarial")):
    """One new-test draw and one residual split per strategy; returns F1 for both strategies."""
    residual, new_test, nt_info = split(items, new_test_strategy, new_test_frac, 1000 + draw_seed)
    out = {"draw_seed": draw_seed, "split_seed": split_seed, "new_test_frac": new_test_frac,
           "new_test_n": len(new_test), "new_test_tv": nt_info["tv_end"], "strategies": {}}
    trains = {}
    for strat in strategies:
        train, evals, info = split(residual, strat, 0.1, 2000 + 97 * draw_seed + split_seed)
        tagger = train_crf(train, os.path.join(workdir, "crf-%d-%d-%s.model" % (draw_seed, split_seed, strat)))
        trains[strat] = (train, tagger)
        out["strategies"][strat] = {
            "train_n": len(train), "eval_n": len(evals), "split_tv": info["tv_end"],
            "eval_f1": morpheme_f1([s for _, s in evals], predict(tagger, [w for w, _ in evals])),
            "new_test_f1": morpheme_f1([s for _, s in new_test], predict(tagger, [w for w, _ in new_test])),
            "new_test_unseen_rate": unseen_rate(new_test, train),
        }
    seen = seen_subset(new_test, *[t for t, _ in trains.values()])
    out["seen_n"] = len(seen)
    for strat, (_, tagger) in trains.items():
        out["strategies"][strat]["seen_f1"] = morpheme_f1([s for _, s in seen], predict(tagger, [w for w, _ in seen])) if seen else None
    return out


def coverage_estimate(tagger, train, evals, u_hat):
    """Eval F1 split by morpheme coverage, reweighted to an expected unseen rate u_hat."""
    vocab = {m for _, s in train for m in s}
    seen = [it for it in evals if all(m in vocab for m in it[1])]
    unseen = [it for it in evals if not all(m in vocab for m in it[1])]
    f = {}
    for name, part in (("seen", seen), ("unseen", unseen)):
        f[name] = morpheme_f1([s for _, s in part], predict(tagger, [w for w, _ in part])) if part else None
    if f["seen"] is None or f["unseen"] is None:
        return None, f, len(unseen) / len(evals)
    return (1 - u_hat) * f["seen"] + u_hat * f["unseen"], f, len(unseen) / len(evals)


def run_draw(items, draw_seed, workdir, new_test_frac=0.2):
    """Extension unit: one adversarial new-test draw, one split per strategy, raw and reweighted eval estimates."""
    residual, new_test, nt_info = split(items, "adversarial", new_test_frac, 5000 + draw_seed)
    ref_train, ref_eval = random_split(residual, 0.1, 6000 + draw_seed)
    u_hat = unseen_rate(ref_eval, ref_train)
    out = {"draw_seed": draw_seed, "new_test_n": len(new_test), "new_test_tv": nt_info["tv_end"],
           "u_hat": u_hat, "strategies": {}}
    for strat in ("random", "adversarial", "holdout"):
        train, evals, info = split(residual, strat, 0.1, 7000 + draw_seed)
        tagger = train_crf(train, os.path.join(workdir, "crf-%d-%s.model" % (draw_seed, strat)))
        est, parts, eval_unseen = coverage_estimate(tagger, train, evals, u_hat)
        new_f1 = morpheme_f1([s for _, s in new_test], predict(tagger, [w for w, _ in new_test]))
        eval_f1 = morpheme_f1([s for _, s in evals], predict(tagger, [w for w, _ in evals]))
        out["strategies"][strat] = {
            "split_tv": info["tv_end"], "eval_f1": eval_f1, "new_test_f1": new_f1,
            "eval_unseen_rate": eval_unseen, "new_test_unseen_rate": unseen_rate(new_test, train),
            "eval_seen_f1": parts["seen"], "eval_unseen_f1": parts["unseen"], "reweighted_eval": est,
            "raw_abs_error": abs(eval_f1 - new_f1),
            "reweighted_abs_error": abs(est - new_f1) if est is not None else None,
        }
    return out
