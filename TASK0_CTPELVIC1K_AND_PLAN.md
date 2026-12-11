# Week 1 & Task 0: CTPelvic1K Summary, Sub-Dataset Inspection, and nnU-Net Plan Comparison

## 1. One-Page Summary of the CTPelvic1K Paper (Liu et al., IJCARS 2021)
- **Data Sources:** `CTPelvic1K` aggregates **1,184 pelvic CT volumes** across seven heterogeneous sub-datasets (`ABDOMEN`, `COLONOG`, `MSD-T10`, `KITS19`, `CERVIX`, `CLINIC`, and `CLINIC-metal`) collected from public repositories (TCIA, MSD, KiTS19) and clinical hospital cohorts, spanning preoperative, postoperative, contrast-enhanced, and severe metal-implant scans.
- **Annotation Pipeline:** Liu et al. developed a **semi-automatic iterative human-in-the-loop pipeline**: an initial deep network trained on a small seed set generated coarse predictions, which experienced clinicians refined slice-by-slice into four anatomical labels (**1: Sacrum**, **2: Left Hip Bone**, **3: Right Hip Bone**, **4: Lumbar Spine**) over multiple refinement rounds.
- **Baseline Results:** Using 3D nnU-Net baselines, Liu et al. reported ~0.95-0.98 Dice on clean adult scans, with boundary degradation on severe metal-artifact scans (`CLINIC-metal`) and cross-domain shifts.

## 2. CTPelvic1K Sub-Dataset Inspection & Split Design

| Sub-Dataset | Source Type | Cases (Full / Used) | Typical Voxel Spacing (mm) | Typical In-Plane Size | Role in Our Study |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **COLONOG** | TCIA CT Colonography | 825 / subset | ~0.7-0.9 x 0.7-0.9 x 1.0-1.5 | 512 x 512 | Training / Val (Exp 1) |
| **KITS19** | Kidney Tumor CT | 44 / subset | ~0.7-0.9 x 0.7-0.9 x 1.0-3.0 | 512 x 512 | Training / Val (Exp 1) |
| **CERVIX** | Cervical Cancer CT | 41 / subset | ~0.9-1.0 x 0.9-1.0 x 2.5-3.0 | 512 x 512 | Training / Val (Exp 1) |
| **CLINIC** | Clinical Hospital CT | 103 / 18 held-out | ~0.7-0.9 x 0.7-0.9 x 0.8-1.5 | 512 x 512 | **Held-Out External Clean Test (Exp 2)** |
| **CLINIC-metal** | Post-Op Metal Implant CT | 75 / 14 held-out | ~0.7-0.9 x 0.7-0.9 x 0.8-1.5 | 512 x 512 | **Held-Out External Metal Test (Exp 2)** |

## 3. nnUNetPlans.json Comparison: Pelvic CT (Project 2) vs. Brain Hippocampus MRI (Project 1)

| Configuration Parameter | Project 1: Brain Hippocampus (MRI) | Project 2: Pelvic Bones (CTPelvic1K CT) | Engineering & Physics Rationale |
| :--- | :--- | :--- | :--- |
| **Modality & Intensity Scale** | T1-weighted MRI (arbitrary scanner units) | Diagnostic CT (calibrated Hounsfield Units, HU) | CT Hounsfield Units have physical tissue meaning (air = -1000 HU, water = 0 HU, cortical bone = +300 to +1900 HU). |
| **Intensity Normalization** | **Per-case Z-score normalization** (`(I - mean) / std` per image) | **Dataset-wide foreground CT clipping + global Z-score** (clipping to `[0.5, 99.5]` foreground percentiles, subtracting global foreground mean, dividing by global foreground std) | Per-case Z-scoring on MRI removes arbitrary scanner gain; on CT, preserving absolute HU differences separates high-density bone from soft tissue and metal streaks across scanners. |
| **Target Voxel Spacing** | High isotropic resolution (~1.0 x 1.0 x 1.0 mm) | Anisotropic clinical CT spacing (~0.8 x 0.8 x 1.5-2.5 mm) | Preserves sharp axial cortical bone edges while avoiding excessive Z-axis interpolation artifacts across thick-slice CT scans. |
| **3D Patch Size** | Small compact patch (~40 x 56 x 40 voxels) | Large volumetric patch (~96 x 160 x 160 / 128^3 voxels) | Pelvic hip bones and sacrum span large anatomical fields of view; larger 3D context is required to distinguish left vs. right hip bones and sacral vertebrae. |
