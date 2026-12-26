# Maghrebi Arabic dialect identification across scripts

Analysis companion for *Arabizi and Mixed-Script Maghrebi Arabic Dialect Identification — Transliterate, Adapt, or Specialize?*

## Run the checks

From this directory, with Python 3.10 or later, run

```sh
python verify.py
python -c "from baseline import rule_translit; print(rule_translit('عحقّ غ؟'))"
```

Both commands work offline with the Python standard library. The second command prints `379 gh?`. The baseline also accepts UTF-8 lines on standard input.

The verifier checks the 2,104 aggregate entries, compares 1,074 values with earlier rounded exports, and recomputes natural recalls from correct and total counts for 19 conditions. It checks paired differences on the natural sets, the order of the density contrasts, bootstrap tail probabilities where tail counts are available, and Holm adjustment for 232 comparisons plus 12 sensitivity checks. For the runs with separate accounts it recomputes all scores from the confusion counts and checks the 38 tests. It also counts the answers of the native speakers. It reads synthetic macro-F1 from the aggregate export. Aggregate results cannot recover individual predictions, their pairing, or bootstrap draws.

| Condition | QADI synthetic macro-F1 | NADI-2023 synthetic macro-F1 | Combined natural macro recall |
|---|---:|---:|---:|
| C0 · MARBERTv2 | 0.183 | 0.297 | 0.371 |
| C2 · synthetic augmentation | 0.574 | 0.694 | 0.381 |
| C4 · transliteration front-end | 0.609 | 0.818 | 0.484 |
| S0-dz · DziriBERT | 0.270 | 0.496 | 0.739 |

**QADI partitions share accounts.** The QADI development and test sets are parts of a public copy, not official partitions. All 206 identified test accounts also occur in the training sample. We therefore repeated the experiments with separate accounts (325 eligible accounts, 284 of them in the 2,996 test tweets of five runs).

| Condition | QADI Arabic script, original | separate accounts | QADI synthetic, original | separate accounts | Combined natural, original | separate accounts |
|---|---:|---:|---:|---:|---:|---:|
| C0 | 0.754 | 0.641 | 0.183 | 0.235 | 0.371 | 0.371 |
| C2 | 0.760 | 0.653 | 0.574 | 0.485 | 0.381 | 0.362 |
| C4 | 0.748 | 0.638 | 0.609 | 0.585 | 0.484 | 0.480 |
| S0-dz | 0.738 | 0.654 | 0.270 | 0.353 | 0.739 | 0.720 |

All scores measure agreement with the corpus label, not dialect validity. In a pilot, speakers of the label country accepted 61 and rejected 32 of 100 Arabic-script QADI texts.

The synthetic sets cover four countries. The combined natural evaluation averages recall for Morocco, Algeria and Tunisia equally. Libya is a possible prediction, without any Libyan gold items in these natural sets. The natural sets differ in source and genre. For the original partition, C2 versus C0 and S0-dz versus C2 on combined macro recall are descriptive comparisons; with separate accounts both were tested (`results/separate_accounts/tests.csv`).

## Files and provenance

- [Character map](character_map.json) and [rule baseline](baseline.py) reproduce the 52 mappings and fallback from cell 6 of both original generator notebooks (02 and 02b), recovered from the saved output of the closing checks (17). Empty values delete a character. Unmapped characters pass through. The function does no extra cleaning.
- [Metrics](results/metrics.csv) contains selected columns from the full-precision export of analysis 20. Use `full` for calculations and round only at presentation. Empty `saved` fields mean that no earlier comparison was available. Standard deviations use the population convention.
- [Main comparisons](results/main_tests.csv), [direct comparisons](results/direct_tests.csv) and [Arabic-script comparisons](results/script_tests.csv) contain aggregate results from analysis 13. Use `p_holm_add1` for inference. For the available contrasts, prefer differences and intervals in `metrics.csv` over earlier rounded exports. The older French bins are excluded.
- [Bin statistics](results/density_recall.csv), [density tests](results/density_tests.csv) and [source and method metadata](results/density_method.json) are from analysis 18. The label `original` denotes the primary resampling scheme on **corrected** bins. Each gap is low minus high.
- [Separate accounts](results/separate_accounts/) holds the runs with separate training and test accounts: design, scores with 95% intervals, 38 tests, confusion counts per run and the 60 trainings. Intervals keep the four decimals saved by the analysis. Counts per account are not released, so the intervals cannot be recomputed from these files.
- [Origin of the QADI partitions](results/qadi_partition.json) gives sizes, empty items and shared accounts. [Class weights](results/class_weights.csv) gives macro-F1 with equal class weights, F1 per class and the shares of predicted countries.
- [Judgments of native speakers](annotations/) gives the answers on 250 texts and 60 counted errors, and the 1,500 predictions of S0-dz and C4 on the 150 natural texts among them, without texts and without personal information, with the exact questions and instructions.
- The label `Table 9` in `metrics.csv` is the number in an earlier version of the paper. It is now Table 5.
- [Reconstruction guide](METHODS.md) lists required data, splits, training settings and limitations.
- [Analysis functions](analysis/) adapt the classification, bootstrap and language-tag calculations for locally supplied arrays. They cover selected analyses. The aggregate archive does not contain the complete training pipeline, raw annotation forms, account codes, model weights, restricted corpora or per-item predictions other than those in `annotations/`.

## Optional analysis tests

Use a fresh environment and install the optional analysis dependencies. Versions in the requirements file are compatibility ranges for this code.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

The tests use synthetic fixtures. For a local analysis, call `analysis.metrics.pooled` with one probability array per natural set, in MYC Latin, NArabizi, TUNIZI order. Each array has shape (seeds, items, 4), with columns MA, DZ, TN, LY. The returned metrics are per seed. For paired tests, align item order and seed order before calling `bootstrap_paired`. Use `bootstrap_distinct_items` for different MYC subsets sharing trained seeds. Use `summarize_family` on every contrast in a family together.

## Licences

- Code: MIT, see [LICENSE](LICENSE).
- Judgments and predictions in `annotations/`: CC BY 4.0, see [annotations/LICENSE](annotations/LICENSE).
- Corpora and pre-trained models are not included and keep the terms of their providers.

## Data access

Obtain data from the providers under their individual terms. Keep local data outside this directory. A data source link does not grant redistribution rights.
