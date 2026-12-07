# Reproducing and replicating "gzip beats BERT"

*Group members: TODO.*

**Paper:** Zhiying Jiang, Matthew Yang, Mikhail Tsirlin, Raphael Tang, Yiqin Dai, Jimmy Lin. 2023.
"Low-Resource" Text Classification: A Parameter-Free Classification Method with Compressors.
In *Findings of the Association for Computational Linguistics: ACL 2023*, pp. 6810–6828.
https://doi.org/10.18653/v1/2023.findings-acl.426 — code: https://github.com/bazingagin/npc_gzip
— critique: Ken Schutte, [Bad numbers in the "gzip beats BERT" paper?](https://kenschutte.com/gzip-knn-paper/) (part 1) and [part 2](https://kenschutte.com/gzip-knn-paper2/), 2023.

## Introduction

*TODO (once results are in).*

## What the study is about

 
### Research question and results

- **Main research question or hypothesis, and why it is significant:** *TODO*
- **Gap addressed and prior work it builds upon or differs from:** *TODO*
- **Primary objectives, and secondary or exploratory questions (if any):** *TODO*
- **Key results:** *TODO*

### What reproducing requires

- **Data, source code, software and inputs:** *TODO*
- **Methods and algorithms:** *TODO*
- **Material resources:** *TODO*

### Ambiguities and variability factors

*TODO*

## Reproducibility

### Scope

We reproduce the gzip results of **Table 5 (low-resource datasets, full data)**:
KinyarwandaNews, KirundiNews, DengueFilipino and SwahiliNews, with the full training
and test sets. This is the table behind the claim that gzip beats BERT. The method
compares every test text with every training text, so its cost is
n_test × n_train NCD computations. We measured about 19 000 per second on our machine
(8 CPU cores, 7 GB RAM, no GPU):

| Dataset | NCD computations | Estimated time | Status |
|---|---|---|---|
| KirundiNews, DengueFilipino | 3–13 M | 3 min | done |
| KinyarwandaNews | 72 M | 1 h | done |
| SwahiliNews | 163 M | 2.5 h | done |
| 20News (Table 3) | 85 M | 1–3 h (long texts) | feasible, not done |
| R8, R52, Ohsumed (Table 3) | 7–17 M | minutes | data not shipped by the code ([issue #17](https://github.com/bazingagin/npc_gzip/issues/17)) |
| AG News (Table 3) | 912 M | ~13 h | feasible overnight, not done |
| SogouNews, DBpedia, YahooAnswers | 27–84 G | 2 to 7 weeks | out of reach |

The baselines (BERT, mBERT, LSTM…) are not reproduced: the repository contains no code
for them, and BERT would need a GPU. We compare with the values printed in the paper.

### How to reproduce the results

1. **Requirements**
   - Docker; about 5 GB of disk (image and distance matrices); no GPU.
   - Inside the image: Python 3.7.17 and the exact versions of
     `original_codebase/requirements.txt` (datasets 2.13.1, numpy 1.21.6, torch 1.13.1,
     torchtext 0.14.1, …). The full list actually installed is saved in
     [results/env/pip-freeze.txt](results/env/pip-freeze.txt).
   - Choices we made:
     - original code pinned at commit `928659e` (last commit of the repository);
     - torch installed from the **CPU** wheel index (`1.13.1+cpu`): the method never uses
       the GPU, torch is only imported by torchtext;
     - DengueFilipino: the original loader reads local CSV files that the code does not
       download. We take them from the Hugging Face repository `jcblaise/dengue_filipino`
       (`dengue_raw.zip`, SHA-256 checked in [scripts/prepare_data.sh](scripts/prepare_data.sh)).
       See *Deviations* for the two variants (`filipino_2023` and `filipino_2024`).

2. **Setting up the environment**
   ```bash
   docker build -t gzip-repro .
   ```

3. **Reproducing the results**
   ```bash
   docker run --rm -u "$(id -u):$(id -g)" -v "$(pwd):/work" gzip-repro            # all runs
   docker run --rm -u "$(id -u):$(id -g)" -v "$(pwd):/work" gzip-repro \
     bash scripts/run_all.sh kirnews                                              # one run
   ```
   For each run, [scripts/run_dataset.sh](scripts/run_dataset.sh):
   1. computes the gzip distance matrix with the **unmodified** original code
      (`main_text.py --record --para --all_train --all_test`), saved in `work/<run>/`;
   2. scores it with the **original** accuracy code (`--record --score`, k=2):
      `results/<run>/original_score.log`;
   3. re-scores the **same** distances with [scripts/score.py](scripts/score.py):
      the original rule (sanity check), kNN with random tie-breaking (10 seeds) and with
      tie-breaking by decrementing k, for k ∈ {1, 2, 3, 5}, plus statistics on
      duplicates and train/test overlap: `results/<run>/scores.json`.

   [scripts/make_table.py](scripts/make_table.py) then writes
   [results/summary.md](results/summary.md). Running times are in
   `results/<run>/record.time.log`.

   Expected running time on 8 cores (the original code uses 6 processes): KirundiNews
   3 min, DengueFilipino 2.5 min (`filipino_2023`) and 20 s (`filipino_2024`),
   KinyarwandaNews 57 min, SwahiliNews 2 h 30 (peak memory 1.1 GB). The distance matrices take 1.9 GB in `work/`.

4. **Automation (bonus)**
   - [.github/workflows/reproduce.yml](.github/workflows/reproduce.yml) builds the image,
     reproduces KirundiNews and both DengueFilipino variants on every push that touches
     the environment or the scripts, checks that the paper's numbers are obtained again,
     and uploads `results/` as an artifact. The long runs can be started by hand
     (`workflow_dispatch`, input `runs`).

### Reproduced results

All numbers below come from **one** distance matrix per run, computed by the original
code. Only the way neighbours are turned into a prediction changes. The full tables are
in [results/summary.md](results/summary.md).

| Result (table/figure of the paper) | Original | Reproduced | Comment |
|------------------------------------|----------|------------|---------|
| Table 5, KinyarwandaNews, gzip, Full | 0.891 | 0.891 | Reproduced exactly (Schutte: 0.891). Real kNN: k=1 0.835 (Schutte: 0.835), below BERT (0.838); k=3 0.843, slightly above BERT. |
| Table 5, KirundiNews, gzip, Full | 0.905 | 0.906 | Reproduced (Schutte also gets 0.906). |
| Table 5, DengueFilipino, gzip, Full (test = train, as in 2023) | 0.998 | 1.000 | Reproduced (Schutte: 1.000). The 0.002 gap is not explained. |
| Table 5, DengueFilipino, gzip, Full (real test set) | 0.998 | 0.945 | Same code on the 500-row test set that Table 1 describes. |
| Table 5, SwahiliNews, gzip, Full | 0.927 | 0.927 | Reproduced exactly (Schutte: 0.927). Real kNN: k=1 0.850 (Schutte: 0.850), well below BERT (0.897). |

**Does gzip beat BERT once accuracy is computed properly?** Same distances, real kNN
prediction (one label per test sample, numpy's default tie order as in the original code):

| Dataset | BERT (Table 5) | gzip, paper metric (top-2) | gzip k=1 | gzip k=2, random tie | gzip k=3 | gzip k=5 | Best gzip > BERT? |
|---|---|---|---|---|---|---|---|
| KinyarwandaNews | 0.838 | 0.891 | 0.835 | 0.820 | 0.843 | 0.837 | barely (k=3: +0.005) |
| KirundiNews | 0.879 | 0.906 | 0.858 | 0.810 | 0.794 | 0.807 | no |
| DengueFilipino (real test) | 0.979 | 0.945 | 0.864 | 0.846 | 0.884 | 0.893 | no |
| SwahiliNews | 0.897 | 0.927 | 0.850 | 0.843 | 0.883 | 0.887 | no |

**Comment.** The numbers of the paper are reproduced to within 0.002 with the original
code. This only shows that the code computes what the authors say it computes.
The claim that gzip beats BERT on low-resource languages does not hold up:

- **Accuracy metric.** With k=2, a test sample counts as correct when *either* of its
  two neighbours has the right label (Appendix C: "we report the maximum possible
  accuracy"). That is a top-2 score, which a real classifier cannot reach, because it
  must output one label. With a real kNN prediction on the same distances, accuracy
  drops by 5 to 8 points (KinyarwandaNews 0.891 → 0.835, KirundiNews 0.906 → 0.858,
  SwahiliNews 0.927 → 0.850), and gzip falls **below BERT on every dataset with k=1**.
  Even choosing the best k afterwards (which is itself optimistic, since k is chosen
  on the test set), gzip only passes BERT on KinyarwandaNews, by 0.005. Schutte's
  numbers are obtained again exactly (k=1: 0.835, 0.858, 0.850).
- **Data.** In 2023, DengueFilipino's test set was a copy of its training set, so a 1-NN
  finds each test tweet itself. On the real test set, gzip k=1 gets **0.864**, against
  0.979 for BERT. KirundiNews has the same problem to a lesser degree: 85.9% of its test
  texts also appear in the training set.
- **Tie order.** Many training texts are duplicates, so many distances are exactly equal
  (35% of KirundiNews test samples have a tied nearest neighbour). Changing only the
  sorting algorithm (stable sort instead of numpy's default) moves KirundiNews k=1 from
  0.858 to 0.892, and the paper's metric from 0.906 to 0.927.

### Deviations and challenges

- **DengueFilipino changed after the paper.** Until 2024-02-01 the Hugging Face loader of
  `dengue_filipino` read `train.csv` for the test split too (fixed by commit `59af6924a4`,
  "Fix the file pointer in Dataset Loading for Test Split"). The paper (2023) was
  therefore evaluated on a test set equal to its training set (4015 = 4015), which
  explains its ~100% accuracy. We run both: `filipino_2023` (test := train, the setting
  of the paper) and `filipino_2024` (the real 500-row test set served today).
- **The paper contradicts itself on DengueFilipino.** Table 1 says 4K training and
  **500 test** samples, but the 0.998 of Table 5 can only be obtained with test = train:
  on the real 500-row test set, the original code gives 0.945 (`filipino_2024`).
- The raw Filipino data is **multi-label** (1 039 of the 4 015 training tweets have
  several labels, 834 have none). The original loader (`load_filipino`) keeps the first
  label and drops the unlabelled tweets, so we get 3 181 training and 346 test samples
  instead of the 4K and 500 of Table 1. The paper does not say so. This probably explains
  why our k=2 random-tie score on `filipino_2023` (0.925) differs from Schutte's (0.851):
  he loaded the Hugging Face version (4 015 rows), where the label of each tweet is
  derived differently, and he notes texts that appear with conflicting labels. We have
  none, because the original loader assigns labels deterministically.
- **Environment rot.** The README of the original code asks for Python 3.7, so we use
  the official `python:3.7.17-slim-bullseye` image. Its Debian 11 base is end-of-life and
  `apt-get install` failed with 404 errors on `deb.debian.org`. We switched apt to
  `snapshot.debian.org` frozen at 2023-09-19 (the lines are already in the image,
  commented out), and pinned the image by digest.
- **Unpinned transitive dependencies.** `requirements.txt` pins only the direct
  dependencies. In 2026, pip resolved the others to 2024–2026 releases (`certifi 2026.11`,
  `pytz 2026.6`, `xxhash 3.6.1`…). `xxhash 3.6.1` has no Python 3.7 wheel anymore, so pip
  tried to compile it and the build failed. We pin all transitive dependencies to
  versions released by July 2023 in [constraints-2023.txt](constraints-2023.txt) and
  forbid source builds (`--only-binary=:all:`). The versions actually installed are in
  [results/env/pip-freeze.txt](results/env/pip-freeze.txt).
- **Running the container as a non-root user** (so that results are not owned by root)
  makes git refuse to read the root-owned clone ("dubious ownership"). We record the
  commit at build time instead.
- **Ties in distances change the results.** Duplicated texts produce exactly equal
  NCD values: on KirundiNews, the nearest training distance is shared by several
  training samples for 35% of the test samples. The original code orders neighbours
  with `np.argsort` (default quicksort, not stable), so which tied neighbour comes first
  is an implementation detail. With a stable sort on the same distances, the paper's
  metric goes from 0.906 to 0.927 and kNN k=1 from 0.858 to 0.892.
  This is not a random effect (numpy's sort is deterministic), but it depends on the sort
  algorithm and on the order of the training set.
- *TODO*

### Is the original study reproducible?

**The numbers: yes. The conclusion: no.**

- **The numbers are reproducible**, with effort. With the authors' code and data, we get
  the four gzip results of Table 5 (full data) again to within 0.002: 0.891, 0.906,
  1.000 (paper: 0.998) and 0.927. Getting there was not frictionless. We needed to
  freeze apt at a 2023 snapshot, pin about 35 transitive dependencies that
  `requirements.txt` leaves open, and rebuild the 2023 state of DengueFilipino by hand,
  because the dataset was fixed in 2024. Without those steps, the environment does not
  build anymore and the Filipino result changes from ~1.0 to 0.945.
- **The main conclusion, "gzip beats BERT on low-resource languages", is not
  supported.** It rests on two problems that our runs confirm:
  1. a top-2 accuracy presented as an accuracy: with a real kNN, gzip is below BERT on
     all four datasets (k=1), and above it only once, by 0.005, with the best k chosen
     afterwards;
  2. contaminated test sets: DengueFilipino's test set was its training set, and 86% of
     KirundiNews test texts and 52% of KinyarwandaNews test texts are also in the training set.
- **Factors that explain the differences:** the accuracy rule (top-2 vs. one prediction),
  the version of the data (Filipino 2023 vs. 2024), the data loader (multi-label tweets
  reduced to one label, unlabelled ones dropped), and the order of tied neighbours (up to
  3.4 points on KirundiNews from the sorting algorithm alone). None of them is random:
  each one is deterministic, but the paper does not document it.
- **What we did not reproduce:** the baselines (BERT, mBERT, LSTM…), because the
  repository has no code for them, so we compare with the values printed in Table 5. We
  also did not reproduce the large datasets of Table 3 and SogouNews (days to weeks of CPU
  time with the original code), or the few-shot experiments.

## Replication protocol

*TODO*

### Variability factors

| Variability factor | Possible values | Why it is worth considering |
|--------------------|-----------------|-----------------------------|
| *...*              | *...*           | *...*                       |

**Constraints across factors:** *TODO*

### Feature model of the replication

*TODO*

### Hypotheses and expected results

| Variation | Hypothesis | Expected result | Deviation indicating fragility |
|-----------|------------|-----------------|--------------------------------|
| *...*     | *...*      | *...*           | *...*                          |

### Replication executed (optional)

*TODO*

## Conclusion

*TODO*

## AI usage statement

*TODO: *

| Tool and model | Used for | What you checked |
|----------------|----------|------------------|
| Claude Code (Claude Opus 5.5) | Explanation of the paper and of reproduce vs. replicate (Steps 1–2 support) | *TODO* |
| Claude Code (Claude Opus 5.5) | Step 3: Dockerfile, scripts in `scripts/`, checking the Hugging Face history of the datasets, first draft of the reproduction sections of this README | *TODO: what the group reviewed and re-ran* |
