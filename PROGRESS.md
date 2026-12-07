# Weekly Research Progress Log — nnU-Net Pelvic Bone Segmentation

## Week 1 (December 7, 2026)
- **What was done:**
  - Initialized repository structure (`docs/`, `scripts/`, `splits/`, `plans/`, `results/`) and configured `.gitignore` to exclude all imaging files and checkpoints.
  - Completed the 1-page literature summary of *CTPelvic1K* (Liu et al., 2021) covering its 7 sub-datasets, iterative human-in-the-loop annotation protocol, and baseline 3D nnU-Net performance.
  - Authored `scripts/convert_ctpelvic.py` to convert CTPelvic1K volumes into `Dataset101_CTPelvic` while cleanly isolating the held-out external clinical cohort (`CLINIC`) to prevent data leakage.
  - Completed Task 0 technical analysis comparing CT (`CTNormalization`) versus MRI (`ZScoreNormalization`) preprocessing plans in `nnUNetPlans.json`.
- **Results:**
  - Week 1 documentation, conversion pipeline, and repository scaffolding completed.
- **Problems / Blockers:**
  - Confirming compute allocation (lab GPU server access vs. cloud GPU subset) for full ~200 GB `CTPelvic1K` preprocessing.
- **Next steps:**
  - Download `CTPelvic1K` and `Pediatric-CT-SEG`, inspect exact sub-dataset voxel spacings and dimensions, run `nnUNetv2_plan_and_preprocess`, and begin Experiment 1 training.
