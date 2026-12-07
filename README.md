# nnU-Net Mini-Project 2: Pelvic Bone Segmentation from Adult to Pediatric CT

**Author:** Muhammad Abdul Wahab, Pharm.D.  
**Target Lab:** Medical AI Laboratory, Department of Computer Science and Engineering, Soonchunhyang University  

## Project Overview
This repository implements a reproducible `nnU-Net v2` workflow evaluating domain generalization of a 3D full-resolution pelvic bone segmentation model trained on adult CT (`CTPelvic1K`) when applied to:
1. **Unseen Adult Clinical Cohorts (Experiment 2):** Evaluating out-of-distribution generalization on a held-out clinical sub-dataset.
2. **Pediatric Pelvic CT Cohorts (Experiment 3):** Evaluating adult-to-pediatric domain shift across stratified age groups (`0–2`, `3–6`, `7–11`, `12–16` years) in `Pediatric-CT-SEG`, analyzing failure modes at unossified growth plates (triradiate cartilage, femoral head, iliac crest apophysis), and creating manually corrected reference masks.

## Repository Structure
```text
nnunet-pelvis-wahab/
├── README.md                  # Setup instructions, dataset structure, and commands
├── PROGRESS.md                # Weekly progress log
├── .gitignore                 # Excludes raw/preprocessed CT volumes and checkpoints
├── docs/                      # Literature review and Task 0 technical analysis
├── scripts/                   # Conversion, training, and evaluation scripts
├── splits/                    # Held-out external test list, splits_final.json, and pediatric IDs
├── plans/                     # Copy of nnUNetPlans.json
└── results/                   # Evaluation metrics (summary.json), CSV tables, and figures
```

## Setup & Execution Commands
```bash
# 1. Convert CTPelvic1K to nnU-Net format (holding out the external clinical sub-dataset)
python scripts/convert_ctpelvic.py --src /path/to/CTPelvic1K --dst $nnUNet_raw/Dataset101_CTPelvic --held_out CLINIC

# 2. Plan and preprocess
nnUNetv2_plan_and_preprocess -d 101 --verify_dataset_integrity

# 3. Train 3D full-resolution model (fold 0, 250 epochs)
nnUNetv2_train 101 3d_fullres 0 -tr nnUNetTrainer_250epochs

# 4. Predict on held-out external set or pediatric cohort
nnUNetv2_predict -i /path/to/images -o /path/to/pred -d 101 -c 3d_fullres -f 0 -tr nnUNetTrainer_250epochs

# 5. Evaluate predictions against reference masks
nnUNetv2_evaluate_folder /path/to/ref /path/to/pred -djfile dataset.json -pfile plans.json
```
