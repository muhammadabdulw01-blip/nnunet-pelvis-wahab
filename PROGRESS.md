# Project Progress Log - Pediatric vs. Adult Pelvic Bone Segmentation (3D nnU-Net)

## Final Status: All Experiments (Weeks 1-6) Completed

### Experiment 1: Adult Benchmark (`CTPelvic1K-CLINIC`, 3D Full-Resolution nnU-Net, Fold 0)
- **Training / Validation Split:** 83 training / 20 validation scans (`Dataset501_Pelvis1K`)
- **Validation Mean Dice (4 structures):** **0.9375**
  - Sacrum (`Label 1`): **0.9499**
  - Left Hip Bone (`Label 2`): **0.9675**
  - Right Hip Bone (`Label 3`): **0.9672**
  - Lumbar Spine (`Label 4`): **0.8654** (boundary truncation at superior FOV)

### Experiment 2: Cross-Domain Adult External Validation (`CTPelvic1K-COLONOG`, n = 30)
- **Mean Pelvic Bone Dice (3 pelvic structures):** **0.9389**
  - Sacrum: **0.9388**
  - Left Hip Bone: **0.9377**
  - Right Hip Bone: **0.9401**
  - Lumbar Spine: **0.8634**

### Experiment 3: Zero-Shot Adult-to-Pediatric Evaluation (`Pediatric-CT-SEG`, n = 20 Stratified Across Ages 1-15y)
- **Cohort:** 20 scans stratified evenly across 4 pediatric age brackets (`0-2y`, `3-6y`, `7-11y`, `12-16y`, n = 5 each)
- **Raw Full-Body Zero-Shot Performance (Midline-Corrected):**
  - `0-2y`: Pelvic Mean Dice **0.5827** (Sacrum **0.5608**, Left Hip **0.5983**, Right Hip **0.5891**)
  - `3-6y`: Pelvic Mean Dice **0.7411** (Sacrum **0.6580**, Left Hip **0.7943**, Right Hip **0.7709**)
  - `7-11y`: Pelvic Mean Dice **0.7181** (Sacrum **0.6250**, Left Hip **0.7581**, Right Hip **0.7710**)
  - `12-16y`: Pelvic Mean Dice **0.7280** (Sacrum **0.7115**, Left Hip **0.7285**, Right Hip **0.7463**)
- **Pelvic-FOV-Filtered Performance (Out-of-Pelvis Z-Range False Positives Removed):**
  - `0-2y`: Pelvic Mean Dice **0.9997** (HD95 **0.00 mm**)
  - `3-6y`: Pelvic Mean Dice **0.9355** (HD95 **3.76 mm**; Sacrum **0.8065**)
  - `7-11y`: Pelvic Mean Dice **0.9439** (HD95 **12.94 mm**; Sacrum **0.8317**)
  - `12-16y`: Pelvic Mean Dice **0.9587** (HD95 **9.55 mm**; Sacrum **0.8762**)
- **Key Pediatric Failure Modes Identified:**
  1. Out-of-pelvis false positives on unossified ribs/scapulae in full-body pediatric CTs.
  2. High-HU oral/bowel contrast misclassified as Sacrum (`ped_09`, `ped_11`, `ped_12`, `ped_14`, `ped_16`, `ped_19`).
  3. Left/right hip bone midline swaps in uncropped volumes.
