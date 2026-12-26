# Reconstruction guide

These steps describe the recorded experimental design. Exact recovery depends on having the same data snapshots, original partition assignments, code and checkpoints. Some download dates, random states, preprocessing details and software versions remain unavailable. Newly trained models may produce different outputs.

## 1. Assemble the data locally

1. Obtain [QADI](https://aclanthology.org/2021.wanlp-1.1/), in the copy named below, and [NADI-2023](https://aclanthology.org/2023.arabicnlp-1.62/) through the providers. Keep MA, DZ, TN and LY. The experiments use a public copy of QADI on Hugging Face, [Abdelrahman-Rezk/Arabic_Dialect_Identification](https://huggingface.co/datasets/Abdelrahman-Rezk/Arabic_Dialect_Identification): 8,000 tweets per country from its training part (sampling seed 42), and its validation and test parts as development and test sets. These are **not** official QADI partitions. The official release has no development set and a different test set. The provider published the code of the split ([notebook](https://github.com/Abdelrahmanrezk/dialect-prediction-with-transformers/blob/025f20fcd4f4265210286202c1211bed84070992/notebooks/Split%20Data%20into%20train,%20validation%20and%20test.ipynb), [function](https://github.com/Abdelrahmanrezk/dialect-prediction-with-transformers/blob/025f20fcd4f4265210286202c1211bed84070992/assets/data_shuffling_split.py#L40-L73), [upload](https://github.com/Abdelrahmanrezk/dialect-prediction-with-transformers/blob/025f20fcd4f4265210286202c1211bed84070992/notebooks/Load%20Dataset%20into%20huggingface.ipynb)): 2% of 458,197 tweets for validation, then 2% of the rest for testing, both drawn at tweet level and stratified by country. The published code specifies no random seed, so exact reproduction of the historical assignment cannot be guaranteed from the code alone. Use the parts of the copy as they are. It does not group tweets by account (see section 5). Seed 42 belongs only to the draw of 8,000 tweets per country. An earlier version of this guide called these parts official, which was wrong. The official NADI-2023 development split is an external test. Do not tune on it. The NADI-2021 and MADAR script census is separate.
2. Replace URLs and mentions with placeholders. Keep Arabic, Latin, digits and spaces. Treat line breaks as spaces, shorten runs of three or more identical characters to two and collapse extra spaces. Keep Arabizi digits. Preserve item order, IDs and labels privately across the two scripts.
3. Acquire [MYC](https://github.com/MouadJb/MYC), [NArabizi](https://github.com/UniversalDependencies/UD_Maghrebi_Arabic_French-Arabizi) and [TUNIZI](https://github.com/chaymafourati/TUNIZI-Sentiment-Analysis-Tunisian-Arabizi-Dataset). Check counts after filtering and deduplication. MYC has 12,543 Arabic, 4,439 Latin and 1,479 mixed texts. The Algerian and Tunisian natural evaluations use 1,286 and 2,949 items. Only the three natural Latin-script sets enter combined macro recall. Corpus membership acts as the country label.
4. The parallel resource of [Touileb and Barnes](https://aclanthology.org/2021.findings-acl.324/) overlaps 1,230 of the 1,286 normalized NArabizi sentences. Exclude it from transliterator training.

## 2. Build the transliterators and paired evaluation sets

- Use Moroccan Arabic/Arabizi sentence pairs from [DODa](https://github.com/darija-open-dataset/dataset) (47,858) and Tunisian pairs rebuilt from token annotations in [TArC](https://github.com/eligugliotta/tarc) (3,798). Group by a hash of the Arabic side for the 90/5/5 train, development and test split. Reuse the original split files if available. The exact hash-to-partition implementation is not bundled.
- Fine-tune separate google/byt5-small models in the two directions. Use Adafactor, learning rate 0.001, 200 warm-up steps, effective batch size 32, three epochs, maximum 512 bytes per side, evaluation every 500 steps and the checkpoint with the lowest development loss. Upsample Tunisian training pairs sixfold. Use four-beam decoding. Normalize half the forward training inputs toward tweet spelling of word-final ta marbuta. Provide no country tag. Lowercase Arabizi input for reverse transliteration.
- For the forward model, process Arabic-token spans of up to 20 tokens. Copy Latin tokens and placeholders. Reject an item when any transliterated span has output/input length ratio outside [0.6, 2.0]. Use the **same retained IDs** for both sides. Confirm 1,435/1,440 QADI test and 397/400 NADI development pairs. Training augmentation keeps the Arabic originals. For the reverse front-end rewrite all Latin-letter spans of up to 20 tokens, including French, with a generation budget of twice the input bytes plus 16.
- For generator validation use Arabic-only source pairs and tweet-style input. Score pooled edit distances divided by reference lengths at character and word level. Collapse whitespace for both directions and lowercase for generator scoring. Check the rule predictions with `baseline.rule_translit`. The generator passed its pooled character-error criterion on Moroccan pairs and failed on Tunisian pairs. Generated twins can alter content and spelling cues.

## 3. Classification and comparisons

Use seed order 42, 13, 77, 123, 2026. Fine-tune a linear classification head and encoder with learning rate 0.00002, batch size 64, three epochs, weight decay 0.01, length 128 and checkpoint selection by QADI development macro-F1. XLM-R uses 0.00001 with 10% warm-up. The character SVM uses TF-IDF 3–7 grams, minimum document frequency 2, sublinear term frequency, and balanced classes. In the original partition it is a single deterministic fit. In the runs with separate accounts (section 5) it is fitted once per run, five fits in all.

| Code | Condition |
|---|---|
| C0, C0r | UBC-NLP/MARBERTv2 on Arabic script, first run and rerun |
| C1 | Remove Latin-bearing tokens except all-caps placeholders, drop two empty items |
| C2, C2r | MARBERTv2 with generated training and development twins, first run and rerun |
| C3 | Sampled twins, top-p 0.95 and temperature 1 |
| C4, C5 | Reverse transliteration followed by C0r and C2r respectively |
| C6a, C6 | FacebookAI/xlm-roberta-base without and with twins |
| S0-dz, S2-dz | alger-ia/dziribert without and with twins |
| S0-mix, S2-mix | SI2M-Lab/DarijaBERT-mix without and with twins |
| S2-az | SI2M-Lab/DarijaBERT-arabizi with twins |
| F | Average C5 and S2-dz probability vectors |
| Fctl-seed, Fctl-C2r | Average C5 with the next cyclic C5 seed or the matching C2r seed |

For a bootstrap draw, sample seeds and items with replacement. Keep paired predictions aligned. For distinct MYC subsets share the seed draw and sample items separately. Use 10,000 replicates and unadjusted 2.5 and 97.5 percentiles. Count ties in both tails. With m the smaller tail count, use min(1, 2(1+m)/10001) and Holm correction within each listed family. In the main test file group by the family column. Direct and Arabic-script tests are two additional families. Each density method forms its own family of 12.

## 4. Density analysis

Use the Universal Dependencies revision and split digests in `results/density_method.json`. Parse train, dev and test with `analysis.density.parse_ud`. Deduplicate on sentence text and align normalized text keys bijectively with the local evaluation order. Count both LangO=fr and lango=fr on integer-ID words. Divide the sum by word count per sentence. The corrected bin sizes are 341, 395, 331, 219. For MYC mixed use the fraction of whitespace tokens containing a Latin character, with upper-inclusive cutoffs 0.25, 0.5 and 0.75.

Pass dictionaries keyed by `narabizi` and `myc_mixed` to `analysis.density.evaluate(assignment, correct)`. Assign each item a zero-based bin number. Supply binary correctness arrays of shape (6, 5, items) in C0r, C4, C5, S0-dz, S2-dz, F order. The primary calculation restarts the random generator separately for each bin. The sensitivity calculation explicitly shares model seed draws across the two bins and samples their items separately. Both use low minus high.

## 5. Accounts shared by QADI training and test tweets

`results/qadi_partition.json` holds the counts. No file names the account of a tweet, so the accounts were recovered as follows.

1. Match each text of the training sample and of the test set to the public copy and take its tweet number. The development set was not matched, so its overlap is unknown.
2. The numbers in the copy are rounded. Take the same number if it is in the official QADI training list, otherwise the only official number within 256. For 95 training tweets and one test tweet there was no single candidate, and the number of the copy was used.
3. Ask the public embed service of X for the tweet and read the account. Accept it if at least half of the distinct Arabic words of our cleaned text (two letters or more) are in the returned tweet. All words were found for 29,500 of the 29,509 accepted tweets. This check goes in one direction and does not show that the texts are identical. Keep a salted code only.

The account is known for 1,288 of 1,440 test tweets (206 accounts) and 28,221 of 32,000 training tweets. All 206 test accounts also occur in the training sample. This is a lower bound, because 152 test tweets have no known account.

**Runs with separate accounts.** A stricter rule (at least 90% of the words, one matching tweet) leaves 29,503 tweets of 325 eligible accounts. The accounts of each country are divided into five parts. Run k uses seed k of the list above and is tested on part k. Development accounts are kept apart from training and test accounts. In each of the five runs a check in the code confirmed that no identified account is shared between the training, development and test sets. Training has 4,750 tweets per country; test sets are balanced, with at most 20 tweets per account. Over the five runs, 284 accounts contribute 2,996 test tweets. The control C0-shared has an equally sized training set and is evaluated on the same held-out test tweets. Account overlap is permitted, while test tweets are excluded from its training. In each run 50 or 51 of the 56 to 59 test accounts also occur in its training tweets. The classifier training settings follow section 3. In these runs, C4 uses C0 and C5 uses C2. The independent reruns C0r and C2r were omitted. For each of 10,000 bootstrap replicates on QADI, we resampled runs and then test accounts within each selected run and country. For NADI-2023 and the natural sets, we resampled runs and texts. The runs used PyTorch 2.14.1 and Transformers 5.24.1. `results/separate_accounts/` holds the design, scores, tests, counts per run and trainings. The intervals are unadjusted 95% intervals and the final p-values are Holm-adjusted, so an interval can exclude zero although the adjusted p-value is above 0.05.

The two QADI versions differ in training size, class balance and test tweets as well as in accounts. The library versions may differ too, because those of the original classifier runs could not be recovered. The two sets of scores are therefore not directly comparable. The control used the same library versions as the runs with separate accounts, and only the control isolates shared accounts. The accounts of NADI-2023 were not compared with those of QADI. Tweets that are no longer public cannot be matched again, so a later recovery will give fewer accounts.

## Scope

The offline verifier checks exported values and arithmetic. Training, individual predictions, overlap detection, human assessment and the complete calibration pipeline cannot be regenerated from these aggregates alone. Local reproductions should document the snapshots, split code, environment and deviations used.
