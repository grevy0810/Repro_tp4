### A. Reproduction of the paper and of Schutte's critique (same distances)

| run | train/test | paper (Table 5) | Schutte: original code | ours: original code (top-2) | Schutte: kNN k=1 | ours: kNN k=1 | Schutte: k=2 random tie | ours: k=2 random tie (10 seeds) |
|---|---|---|---|---|---|---|---|---|
| kinnews | 17014/4254 | 0.891 | 0.891 | **0.891** | 0.835 | **0.835** | 0.828 | **0.820** ± 0.004 |
| kirnews | 3689/923 | 0.905 | 0.906 | **0.906** | 0.858 | **0.858** | 0.807 | **0.810** ± 0.006 |
| filipino_2023 | 3181/3181 | 0.998 | 1.000 | **1.000** | 0.999 | **1.000** | 0.851 | **0.925** ± 0.004 |
| filipino_2024 | 3181/346 | 0.998 | 1.000 | **0.945** | 0.999 | **0.864** | 0.851 | **0.846** ± 0.010 |
| swahili | 22207/7338 | 0.927 | 0.927 | **0.927** | 0.850 | **0.850** | 0.842 | **0.843** ± 0.002 |

### B. Does gzip still beat BERT with a proper kNN accuracy?

| run | BERT (Table 5) | mBERT (Table 5) | gzip top-2 (paper metric) | gzip k=1 | gzip k=1, stable tie order | gzip k=3 | gzip k=1 > BERT? | nearest distance tied | test texts also in train |
|---|---|---|---|---|---|---|---|---|---|
| kinnews | 0.838 | 0.835 | 0.891 | 0.835 | 0.832 | 0.843 | no | 52.4% | 52.3% |
| kirnews | 0.879 | 0.874 | 0.906 | 0.858 | 0.892 | 0.794 | no | 35.2% | 85.9% |
| filipino_2023 | 0.979 | 0.983 | 1.000 | 1.000 | 1.000 | 0.961 | yes | 3.8% | 100.0% |
| filipino_2024 | 0.979 | 0.983 | 0.945 | 0.864 | 0.864 | 0.884 | no | 27.5% | 2.6% |
| swahili | 0.897 | 0.906 | 0.927 | 0.850 | 0.851 | 0.883 | no | 2.5% | 0.5% |
