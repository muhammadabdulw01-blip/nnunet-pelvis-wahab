# Pelvic Bone Segmentation from Adult to Pediatric CT (3D nnU-Net)

**Author:** Muhammad Abdul Wahab  
**Department:** Department of Computer Engineering, Soonchunhyang University  

## Repository Structure
- `README.md`: Setup, dataset overview, and exact reproduction commands
- `PROGRESS.md`: Weekly experimental log and quantitative results
- `TASK0_CTPELVIC1K_AND_PLAN.md`: Week 1 paper summary, sub-dataset table, and CT vs. MRI `nnUNetPlans.json` comparison
- `.gitignore`: Excludes raw/preprocessed CT volumes, masks, DICOMs, and `.pth` checkpoints
- `scripts/`: Conversion, midline L/R anatomical post-processing (`fix_lr.py`), and evaluation scripts
- `splits/`: Held-out external test set definitions and the 20 age-stratified pediatric cases (`0-2`, `3-6`, `7-11`, `12-16` years)
- `plans/`: Copy of `nnUNetPlans.json` (`3d_fullres`)
- `results/`: Dated quantitative CSV tables, JSON summaries, training curves, and failure visualizations
