"""Re-score the distance matrices recorded by the original code.

The original accuracy (experiments.py, KnnExpText.calc_acc with rand=False) marks a
test sample as correct when the true label is among the labels tied for the most votes.
With k=2 and two different neighbour labels, this is top-2 accuracy, not kNN accuracy
(Schutte 2023). This script recomputes, from the SAME distances:

  paper_top2      the original rule (sanity check: must equal the original output)
  knn{k}_random   kNN, ties broken uniformly at random (mean/std over 10 seeds)
  knn{k}_decr     kNN, ties broken by decrementing k until there is no tie
                  (i.e. the closest of the tied classes wins)

It also reports data statistics: duplicates and train/test overlap (exact text match).
The labels and texts are loaded with the original data.py loaders, in the same order
as main_text.py, so row i of the distance matrix is test sample i.
"""
import argparse
import glob
import json
import os
import re
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.environ.get("NPC_CODE", "/opt/npc_gzip/original_codebase"))
import data as npc_data  # noqa: E402  (original loaders)

SEEDS = range(10)
KS = (1, 2, 3, 5)


def load(dataset, data_dir):
    if dataset == "kinnews":
        return npc_data.load_kinnews_kirnews("kinnews_kirnews", "kinnews_cleaned")
    if dataset == "kirnews":
        return npc_data.load_kinnews_kirnews("kinnews_kirnews", "kirnews_cleaned")
    if dataset == "swahili":
        return npc_data.load_swahili()
    if dataset == "filipino":
        return npc_data.load_filipino(data_dir)
    if dataset in ("R8", "R52"):
        return npc_data.load_r8(data_dir)
    if dataset == "20News":
        return npc_data.load_20news()
    raise ValueError(dataset)


def load_distances(distance_dir):
    """Concatenate the test_dis_idx_from_<a>_to_<b>.npy chunks in test order."""
    chunks = []
    for fn in glob.glob(os.path.join(distance_dir, "*.npy")):
        a, _ = map(int, re.findall(r"from_(\d+)_to_(\d+)", fn)[0])
        chunks.append((a, fn))
    chunks.sort()
    return [np.load(fn) for _, fn in chunks]


def votes(neigh_labels):
    """Labels tied for the most votes, in order of first appearance (= closeness)."""
    c = Counter(neigh_labels)
    best = max(c.values())
    return [l for l in dict.fromkeys(neigh_labels) if c[l] == best]


def predict_decrement(neigh_labels, k):
    while k > 1:
        tied = votes(neigh_labels[:k])
        if len(tied) == 1:
            return tied[0]
        k -= 1
    return neigh_labels[0]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dataset", required=True)
    p.add_argument("--data_dir", default="data")
    p.add_argument("--distance_dir", required=True)
    p.add_argument("--out", required=True)
    args = p.parse_args()

    train, test = load(args.dataset, args.data_dir)
    train_text, train_lab = [t for _, t in train], np.array([str(l) for l, _ in train])
    test_text, test_lab = [t for _, t in test], np.array([str(l) for l, _ in test])

    kmax = max(KS)
    # Two neighbour orderings: numpy's default argsort (what the original code uses,
    # not stable among equal distances) and a stable one (ties -> lower train index).
    neigh = {"default": [], "stable": []}
    for d in load_distances(args.distance_dir):
        for kind, key in ((None, "default"), ("stable", "stable")):
            idx = np.argsort(d, axis=1, kind=kind)[:, :kmax]
            neigh[key].append(train_lab[idx])
    for key in neigh:
        neigh[key] = np.concatenate(neigh[key])
    n = len(neigh["stable"])
    assert n == len(test_lab), (n, len(test_lab))

    res = {"dataset": args.dataset, "n_train": len(train_lab), "n_test": n}

    # Original rule: correct if true label is among the tied-max labels (k=2).
    for key in neigh:
        res[f"paper_top2_{key}_argsort"] = float(np.mean(
            [test_lab[i] in votes(list(neigh[key][i, :2])) for i in range(n)]))

    # Keys without suffix use the stable ordering; "_default" keys use numpy's default.
    for key, suffix in (("stable", ""), ("default", "_default")):
        nb = neigh[key]
        for k in KS:
            res[f"knn{k}_decr{suffix}"] = float(np.mean(
                [predict_decrement(list(nb[i]), k) == test_lab[i] for i in range(n)]))
            accs = []
            for s in SEEDS:
                rng = np.random.default_rng(s)
                accs.append(np.mean([rng.choice(votes(list(nb[i, :k]))) == test_lab[i]
                                     for i in range(n)]))
            res[f"knn{k}_random_mean{suffix}"] = float(np.mean(accs))
            res[f"knn{k}_random_std{suffix}"] = float(np.std(accs))
            res[f"knn{k}_tie_rate{suffix}"] = float(np.mean(
                [len(votes(list(nb[i, :k]))) > 1 for i in range(n)]))

    # How often the nearest training distance is shared by several training samples.
    res["nearest_distance_tied_rate"] = float(np.mean(np.concatenate(
        [(np.sort(d, axis=1)[:, 0] == np.sort(d, axis=1)[:, 1])
         for d in load_distances(args.distance_dir)])))

    # Data statistics (exact text, after the original loader's processing).
    train_set = set(train_text)
    res["train_unique_texts"] = len(train_set)
    res["test_unique_texts"] = len(set(test_text))
    res["test_in_train_rate"] = float(np.mean([t in train_set for t in test_text]))
    pairs = Counter(zip(train_text, train_lab))
    res["train_texts_with_conflicting_labels"] = sum(
        1 for t, c in Counter(t for t, _ in pairs).items() if c > 1)

    with open(args.out, "w") as f:
        json.dump(res, f, indent=2)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
