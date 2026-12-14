# Changelog

## Fixes from earlier feedback (Milestone 4)

This document tracks changes made in response to TA feedback and peer reviews.

Each entry should include the feedback received, who provided it, what was changed, and a link to the relevant pull request or commit.

### Milestone 1 TA Feedback

- **TA, Milestone 1:** Table 4 lists many structure types with only 1–10 bridges, so it is long and hard to read; rare types should be grouped into "Other".
  - **Changes:** In `scripts/eda.py`, structure types with fewer than 20 bridges in the training data are now combined into one "Other (fewer than 20 bridges each)" row, and the table is sorted by number of bridges. This reduces Table 4 from 38 rows to 18. The grouping only affects the table, not the model.
  - **Evidence:** [PR #123](https://github.com/UBC-MDS-2026-27/DSCI-522-ontario-bridge-rehab-predictor/pull/123), closes [#109](https://github.com/UBC-MDS-2026-27/DSCI-522-ontario-bridge-rehab-predictor/issues/109).
- **TA feedback — Teamwork Contract:** The contract lacked a specific role rotation schedule, a default internal deadline, a realistic weekly workload arrangement, and a fair PR reviewer assignment system.
  - **Changes:** Added a four-week role rotation schedule, a default Friday 6 PM internal deadline, a flexible weekly workload arrangement, and explicit PR reviewer assignments.
  - **Evidence:** [Revised teamwork contract](TEAMWORK_CONTRACT.md).
  - **Responsible team member:** @rshanhluf16.
- **TA feedback — Link to Contributing and Code of Conduct:** `README.md` did not provide links to the Code of Conduct.
  - **Changes:** Link to Code of Conduct to allow contributors to access easier.
  - **Evidence:**: [PR #139](https://github.com/UBC-MDS-2026-27/DSCI-522-ontario-bridge-rehab-predictor/pull/139), closes #114;
- **TA, Milestone 1:** Two minor spelling and wording issues in the report.
  - **Changes:** Corrected "depriciation" to "depreciation" in the Introduction, and reworded "the same Ministry of Transportation's public bridge condition data" to "the same public bridge condition data from the Ministry of Transportation" in the Discussion.
  - **Evidence:** [PR #145](https://github.com/UBC-MDS-2026-27/DSCI-522-ontario-bridge-rehab-predictor/pull/145), closes [#111](https://github.com/UBC-MDS-2026-27/DSCI-522-ontario-bridge-rehab-predictor/issues/111).

### Milestone 2 TA Feedback

No grading deductions were received for Milestone 2.

- **TA feedback — Week 2 oral check-in:** Git needed to be listed as a dependency for Windows users.
  - **Changes:** Updated the README to include Git in the setup requirements.
  - **Evidence:** [PR #71](https://github.com/UBC-MDS-2026-27/DSCI-522-ontario-bridge-rehab-predictor/pull/71).

### Milestone 3 TA Feedback

- **TA feedback — Week 3 scripts:** `eda.py` is hard to read because of the long main function.
  - **Changes:** Updated `eda.py` to use helpers in `src/build_characteristics_table.py` and `src/build_class_balance_table.py`
  - **Evidence:** [PR #141](https://github.com/UBC-MDS-2026-27/DSCI-522-ontario-bridge-rehab-predictor/pull/141).

### Peer Review Feedback

- **Peer review (@barrysiu-connect):** `docker compose pull` failed due to an invalid Docker image reference in `docker-compose.yml`.
  - **Changes:** The image reference was corrected to use a valid SHA tag (`sha-75edd0f`). Verified that `docker compose pull` succeeds and that the analysis container starts successfully with Python 3.14.4.
  - **Evidence:** [Commit 9405be7](https://github.com/UBC-MDS-2026-27/DSCI-522-ontario-bridge-rehab-predictor/commit/9405be7).
  - **Verified by:** @rshanhluf16.

- **Peer review (@barrysiu-connect):** Look into the features of the 18 false negatives to see whether they share characteristics, to help identify weaknesses in the model.
  - **Changes:** Added this as a future direction in the Discussion. It describes comparing the 18 false negatives (Table 8) with correctly flagged bridges on age, material, structure type, region and BCI, notes that findings from 18 bridges would be tentative, and extends the idea to false positives.
  - **Evidence:** [PR #124](https://github.com/UBC-MDS-2026-27/DSCI-522-ontario-bridge-rehab-predictor/pull/124), closes [#110](https://github.com/UBC-MDS-2026-27/DSCI-522-ontario-bridge-rehab-predictor/issues/110); [original review comment](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/25#issuecomment-7534769793).

- **Peer review (@muhighmin):** The `--columns-to-drop` flag in README step 5 appears to do nothing, because the transformer already drops unlisted columns.
  - **Changes:** We confirmed that fitting with and without the flag gives identical results, since only the listed features are used. We kept the flag as an explicit safeguard: dropping `current_bci` means the target can never leak into the model, even if it were added to the feature lists by mistake. `county` is dropped because it is often missing and `region` is used instead. Both reasons are now explained in `scripts/model.py` and the README.
  - **Evidence:** [PR #133](https://github.com/UBC-MDS-2026-27/DSCI-522-ontario-bridge-rehab-predictor/pull/133), closes #132; [review comment](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/25#issuecomment-7565477234).

- **Peer review (@barrysiu-connect):** Exclude data files from Github tracking as they are created by the analysis pipeline.
  - **Changes:** Added `data/` folder to `.gitignore` and removes already tracked files.
  - **Evidence:** [PR #138](https://github.com/UBC-MDS-2026-27/DSCI-522-ontario-bridge-rehab-predictor/pull/138), closes #115; [review comment](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/25#issuecomment-7534769793).

- **Peer review (@muhighmin):** Table 7 reports accuracy without a baseline, even though always predicting "no rehabilitation" scores higher.
  - **Changes:** The Methods already explained why F1 is used instead of accuracy. The Results now also state that a baseline always predicting "no rehabilitation" would reach a higher test accuracy than our model, which is why the models are judged by F1.
  - **Evidence:** [PR #137](https://github.com/UBC-MDS-2026-27/DSCI-522-ontario-bridge-rehab-predictor/pull/137), closes #130; [review comment](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/25#issuecomment-7565477234).

- **Peer review (@muhighmin):** The software list in the report's Methods omits pandera and click, which our scripts use.
  - **Changes:** Added pandera and click to the software list in the Methods, with citations in `references.bib`.
  - **Evidence:** [PR #135](https://github.com/UBC-MDS-2026-27/DSCI-522-ontario-bridge-rehab-predictor/pull/135), closes #131; [review comment](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/25#issuecomment-7565477234).

- **Peer review (@harshil2sharma):** Table 6 shows only mean F1 scores; add the standard deviation across folds, since the gap between the models may not be meaningful.
  - **Changes:** `scripts/model.py` now saves the standard deviation of the validation F1 across the five folds, shown as a new column in Table 6. The Results now note that the gap between the RBF SVC and logistic regression is smaller than this variation, so the RBF SVC is not clearly better, and that logistic regression would be easier to interpret.
  - **Evidence:** [PR #136](https://github.com/UBC-MDS-2026-27/DSCI-522-ontario-bridge-rehab-predictor/pull/136), closes #129; [review comment](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/25#issuecomment-7593752279).

- **Peer review (@barrysiu-connect):** Replace Table 5 with a visual representation to make regional rehabilitation proportions easier to interpret.
  - **Changes:** Replaced Table 5 with a bar chart of the proportion of bridges needing rehabilitation soon in each region (Figure 5), made in `scripts/eda.py` from the same data. Added axis labels, a caption, and a cross-reference in the report, and updated the Methods to describe it.
  - **Evidence:** [PR #144](https://github.com/UBC-MDS-2026-27/DSCI-522-ontario-bridge-rehab-predictor/pull/144), closes #112; [review comment](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/25#issuecomment-7534769793).

- **Peer review (@harshil2sharma, point 2):** Improve the handling of missing span details.
  - **Changes:** Extracted `extract_span_summary()` into a reusable function, corrected missing-value handling, added input validation and five unit tests, improved the docstring, and updated the Makefile dependency. Bridges with missing span details now have a span count of 0 and a missing standard deviation. All 18 tests pass, Black formatting passes, and the full pipeline runs successfully. The rounded CV scores, test scores, and confusion matrix remain unchanged.
  - **Evidence:** [PR #121](https://github.com/UBC-MDS-2026-27/DSCI-522-ontario-bridge-rehab-predictor/pull/121).
  - **Responsible team member:** @rshanhluf16.
- **Peer review (@barrysiu-connect):** Present the confusion matrix as a heatmap to improve readability and make the report less table-heavy.
  - **Changes:** No change made. The confusion matrix only has four cells, each labelled with its count, and the Results text states all four values, so a heatmap would add little. To make the report less table-heavy, we replaced Table 5 with a figure instead (see the region chart entry above).
  - **Evidence:** [PR #147](https://github.com/UBC-MDS-2026-27/DSCI-522-ontario-bridge-rehab-predictor/pull/147), closes #113; [review comment](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/25#issuecomment-7534769793).

### Entry Format

- **Feedback source:** Description of the feedback.
  - **Changes:** Description of the completed fix.
  - **Evidence:** Link to the pull request or commit.