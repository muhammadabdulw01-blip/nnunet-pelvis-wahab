# Task 0: Sub-Dataset Inspection & nnU-Net Plan Analysis

## 1. Held-Out External Test Set Strategy
- **Selected Held-Out Sub-Dataset:** `CLINIC` (or `KITS`/`CERVIX` depending on clinical artifact evaluation goals; `CLINIC` represents an external real-world hospital trauma cohort with distinct scanner protocols and post-operative hardware).
- **Data Leakage Prevention:** All cases from the held-out sub-dataset are routed strictly to `imagesTs_external/` and `labelsTs_external/` during conversion and excluded from `imagesTr/` and `labelsTr/`. Consequently, `nnUNetv2_plan_and_preprocess` computes dataset fingerprints (foreground intensity statistics, median spacing, and patch size) solely from the in-distribution training cohorts.

## 2. Sub-Dataset Inventory Template (To Populate After Download)
| Sub-Dataset | Cases | Voxel Spacing (mm) | Image Dimensions (X × Y × Z) | Split Assignment |
| :--- | :--- | :--- | :--- | :--- |
| **COLONOG** | 825 | *Populate via inspect script* | *Populate via inspect script* | Training (`imagesTr`) |
| **MSD-T10** | 155 | *Populate via inspect script* | *Populate via inspect script* | Training (`imagesTr`) |
| **KITS** | 44 | *Populate via inspect script* | *Populate via inspect script* | Training (`imagesTr`) |
| **CERVIX** | 41 | *Populate via inspect script* | *Populate via inspect script* | Training (`imagesTr`) |
| **Abdomen (BTCV)** | 35 | *Populate via inspect script* | *Populate via inspect script* | Training (`imagesTr`) |
| **CLINIC** | 103 | *Populate via inspect script* | *Populate via inspect script* | **Held-Out External Test (Exp 2)** |
| **CLINIC-metal** | 14 | *Populate via inspect script* | *Populate via inspect script* | Optional Stress Test |

## 3. Why nnU-Net Normalizes CT Differently from MRI (`nnUNetPlans.json`)
Comparing our pelvic CT plan (`CTNormalization`) against a brain MRI plan such as Hippocampus (`ZScoreNormalization`):

| Parameter / Step | Brain MRI (`ZScoreNormalization`) | Pelvic CT (`CTNormalization`) |
| :--- | :--- | :--- |
| **Physical Scale of Intensities** | **Arbitrary / Relative:** MRI signal intensity varies with scanner vendor, magnetic field strength, coil sensitivity, and TR/TE sequence settings. | **Quantitative / Physical:** CT voxel values represent calibrated **Hounsfield Units (HU)** (`0 HU` = water, `-1000 HU` = air, `30–80 HU` = soft tissue/cartilage, `300–1500+ HU` = cortical bone). |
| **Normalization Scope** | **Per-Case (Single Volume):** Each scan is normalized independently using its own mean and standard deviation: $(I - \mu_{	ext{case}}) / \sigma_{	ext{case}}$. | **Global Dataset-Wide:** nnU-Net aggregates all foreground voxels across the entire training set to compute global `percentile_00_5`, `percentile_99_5`, global mean ($\mu_{	ext{fg}}$), and global std ($\sigma_{	ext{fg}}$). |
| **Outlier Clipping** | No global intensity clipping is performed prior to z-scoring. | All voxel intensities are first **clipped to `[percentile_00_5, percentile_99_5]`** so extreme values (e.g., metallic implants at `+3000 HU`) do not skew gradient updates, followed by global z-scoring. |
| **Clinical Impact on Pediatric CT** | Per-image z-scoring preserves local tissue contrast within an individual MRI volume. | Preserving quantitative HU values enables the model to distinguish **ossified bone (`>200 HU`)** from **unossified cartilage and growth plates (`40–90 HU`)**, directly explaining why adult models under-segment unossified pediatric structures. |
