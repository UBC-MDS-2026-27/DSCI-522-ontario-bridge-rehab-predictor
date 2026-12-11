# Changelog

## Fixes from earlier feedback (Milestone 4)

This document tracks changes made in response to TA feedback and peer reviews.

Each entry should include the feedback received, who provided it, what was changed, and a link to the relevant pull request or commit.

### Milestone 1 TA Feedback

<!-- Add completed Milestone 1 feedback fixes here. -->

### Milestone 2 TA Feedback

No grading deductions were received for Milestone 2.

### Peer Review Feedback

- **Peer review (@barrysiu-connect):** `docker compose pull` failed due to an invalid Docker image reference in `docker-compose.yml`.
  - **Changes:** The image reference was corrected to use a valid SHA tag (`sha-75edd0f`). Verified that `docker compose pull` succeeds and that the analysis container starts successfully with Python 3.14.4.
  - **Evidence:** [Commit 9405be7](https://github.com/UBC-MDS-2026-27/DSCI-522-ontario-bridge-rehab-predictor/commit/9405be7).
  - **Verified by:** @rshanhluf16.

- **Peer review (@barrysiu-connect):** Look into the features of the 18 false negatives to see whether they share characteristics, to help identify weaknesses in the model.
  - **Changes:** Added this as a future direction in the Discussion. It describes comparing the 18 false negatives (Table 8) with correctly flagged bridges on age, material, structure type, region and BCI, notes that findings from 18 bridges would be tentative, and extends the idea to false positives.
  - **Evidence:** [PR #124](https://github.com/UBC-MDS-2026-27/DSCI-522-ontario-bridge-rehab-predictor/pull/124), closes [#110](https://github.com/UBC-MDS-2026-27/DSCI-522-ontario-bridge-rehab-predictor/issues/110); [original review comment](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/25#issuecomment-7534769793).

### Entry Format

- **Feedback source:** Description of the feedback.
  - **Changes:** Description of the completed fix.
  - **Evidence:** Link to the pull request or commit.