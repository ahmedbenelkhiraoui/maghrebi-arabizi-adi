# Maghrebi Arabic dialect identification across scripts

Analysis companion for *Arabizi and Mixed-Script Maghrebi Arabic Dialect Identification — Transliterate, Adapt, or Specialize?*

## Run the checks

From this directory, with Python 3.10 or later, run

```sh
python verify.py
python -c "from baseline import rule_translit; print(rule_translit('عحقّ غ؟'))"
```

Both commands work offline with the Python standard library. The second command prints `379 gh?`. The baseline also accepts UTF-8 lines on standard input.

The verifier checks the 2,104 aggregate entries, compares 1,074 values with earlier rounded exports, and recomputes natural recalls from correct and total counts for 19 conditions. It checks paired differences on the natural sets, the order of the density contrasts, bootstrap tail probabilities where tail counts are available, and Holm adjustment for 232 comparisons plus 12 sensitivity checks. It reads synthetic macro-F1 from the aggregate export. Aggregate results cannot recover individual predictions, their pairing, or bootstrap draws.

| Condition | QADI synthetic macro-F1 | NADI-2023 synthetic macro-F1 | Combined natural macro recall |
|---|---:|---:|---:|
| C0 · MARBERTv2 | 0.183 | 0.297 | 0.371 |
| C2 · synthetic augmentation | 0.574 | 0.694 | 0.381 |
| C4 · transliteration front-end | 0.609 | 0.818 | 0.484 |
| S0-dz · DziriBERT | 0.270 | 0.496 | 0.739 |

The synthetic sets cover four countries. The combined natural evaluation averages recall for Morocco, Algeria and Tunisia equally. Libya is a possible prediction, without any Libyan gold items in these natural sets. The natural sets differ in source and genre. C2 versus C0 and S0-dz versus C2 on combined macro recall are descriptive comparisons.

## Files and provenance

- [Character map](character_map.json) and [rule baseline](baseline.py) reproduce the 52 mappings and fallback from cell 6 of both original generator notebooks (02 and 02b), recovered from the saved output of the closing checks (17). Empty values delete a character. Unmapped characters pass through. The function does no extra cleaning.
- [Metrics](results/metrics.csv) contains selected columns from the full-precision export of analysis 20. Use `full` for calculations and round only at presentation. Empty `saved` fields mean that no earlier comparison was available. Standard deviations use the population convention.
- [Main comparisons](results/main_tests.csv), [direct comparisons](results/direct_tests.csv) and [Arabic-script comparisons](results/script_tests.csv) contain aggregate results from analysis 13. Use `p_holm_add1` for inference. For the available contrasts, prefer differences and intervals in `metrics.csv` over earlier rounded exports. The older French bins are excluded.
- [Bin statistics](results/density_recall.csv), [density tests](results/density_tests.csv) and [source and method metadata](results/density_method.json) are from analysis 18. The label `original` denotes the primary resampling scheme on **corrected** bins. Each gap is low minus high.
- [Reconstruction guide](METHODS.md) lists required data, splits, training settings and limitations.
- [Analysis functions](analysis/) adapt the classification, bootstrap and language-tag calculations for locally supplied arrays. They cover selected analyses. The aggregate archive does not contain the complete training pipeline, raw annotation forms, model weights, per-item predictions or restricted corpora.

## Optional analysis tests

Use a fresh environment and install the optional analysis dependencies. Versions in the requirements file are compatibility ranges for this code.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

The tests use synthetic fixtures. For a local analysis, call `analysis.metrics.pooled` with one probability array per natural set, in MYC Latin, NArabizi, TUNIZI order. Each array has shape (seeds, items, 4), with columns MA, DZ, TN, LY. The returned metrics are per seed. For paired tests, align item order and seed order before calling `bootstrap_paired`. Use `bootstrap_distinct_items` for different MYC subsets sharing trained seeds. Use `summarize_family` on every contrast in a family together.

## Data access

Obtain data from the providers under their individual terms. Keep local data outside this directory. A data source link does not grant redistribution rights.
