"""Build results/summary.md: paper vs Schutte (2023) vs this reproduction."""
import json
import os

# Table 5 of the paper, "Full" columns (gzip uses k=2 and the top-2 rule).
PAPER = {"kinnews": 0.891, "kirnews": 0.905, "filipino": 0.998, "swahili": 0.927}
BERT = {"kinnews": 0.838, "kirnews": 0.879, "filipino": 0.979, "swahili": 0.897}
MBERT = {"kinnews": 0.835, "kirnews": 0.874, "filipino": 0.983, "swahili": 0.906}
# Schutte's re-runs (blog, part 1): original code, knn1 and knn2r rows.
SCHUTTE_CODE = {"kinnews": 0.891, "kirnews": 0.906, "filipino": 1.000, "swahili": 0.927}
SCHUTTE_KNN1 = {"kinnews": 0.835, "kirnews": 0.858, "filipino": 0.999, "swahili": 0.850}
SCHUTTE_KNN2R = {"kinnews": 0.828, "kirnews": 0.807, "filipino": 0.851, "swahili": 0.842}

RUNS = ["kinnews", "kirnews", "filipino_2023", "filipino_2024", "swahili"]


def f(x):
    return "–" if x is None else f"{x:.3f}"


def main():
    repro, verdict = [], []
    for run in RUNS:
        path = os.path.join("results", run, "scores.json")
        if not os.path.exists(path):
            continue
        r = json.load(open(path))
        ds = r["dataset"]
        repro.append(
            f"| {run} | {r['n_train']}/{r['n_test']} | {f(PAPER[ds])} | "
            f"{f(SCHUTTE_CODE[ds])} | **{f(r['paper_top2_default_argsort'])}** | "
            f"{f(SCHUTTE_KNN1[ds])} | **{f(r['knn1_decr_default'])}** | "
            f"{f(SCHUTTE_KNN2R[ds])} | **{f(r['knn2_random_mean_default'])}** "
            f"± {r['knn2_random_std_default']:.3f} |")
        knn1 = r["knn1_decr_default"]
        verdict.append(
            f"| {run} | {f(BERT[ds])} | {f(MBERT[ds])} | {f(r['paper_top2_default_argsort'])} | "
            f"{f(knn1)} | {f(r['knn1_decr'])} | {f(r['knn3_decr_default'])} | "
            f"{'yes' if knn1 > BERT[ds] else 'no'} | "
            f"{r['nearest_distance_tied_rate']:.1%} | {r['test_in_train_rate']:.1%} |")

    out = (
        "### A. Reproduction of the paper and of Schutte's critique (same distances)\n\n"
        "| run | train/test | paper (Table 5) | Schutte: original code | "
        "ours: original code (top-2) | Schutte: kNN k=1 | ours: kNN k=1 | "
        "Schutte: k=2 random tie | ours: k=2 random tie (10 seeds) |\n"
        "|---|---|---|---|---|---|---|---|---|\n" + "\n".join(repro) + "\n\n"
        "### B. Does gzip still beat BERT with a proper kNN accuracy?\n\n"
        "| run | BERT (Table 5) | mBERT (Table 5) | gzip top-2 (paper metric) | "
        "gzip k=1 | gzip k=1, stable tie order | gzip k=3 | gzip k=1 > BERT? | "
        "nearest distance tied | test texts also in train |\n"
        "|---|---|---|---|---|---|---|---|---|---|\n" + "\n".join(verdict) + "\n")
    with open("results/summary.md", "w") as fh:
        fh.write(out)
    print(out)


if __name__ == "__main__":
    main()
