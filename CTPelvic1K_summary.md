# Literature Summary: CTPelvic1K (Liu et al., 2021)

**Citation:** Liu, P., Han, H., Du, Y., Zhu, H., Li, Y., Gu, F., Xiao, H., Li, J., Zhao, C., Xiao, L., Wu, X., & Zhou, S. K. (2021). *Deep learning to segment pelvic bones: large-scale CT datasets and baseline models.* International Journal of Computer Assisted Radiology and Surgery, 16(5), 749–756.

## 1. Data Sources (Where the Data Come From)
CTPelvic1K aggregates **1,184 3D CT volumes** (over 320,000 axial slices) across **7 distinct sub-datasets** covering diverse clinical indications, scanner vendors, field-of-views (FOV), and contrast phases:
1. **Abdomen (35 cases):** Pre-contrast abdominal CT scans from the *Multi-Atlas Labeling Beyond the Cranial Vault (BTCV)* challenge.
2. **COLONOG (825 cases):** Large-scale CT colonography scans from *The Cancer Imaging Archive (TCIA)*, forming the largest sub-dataset in CTPelvic1K.
3. **MSD-T10 (155 cases):** Contrast-enhanced portal-venous CT scans from *Medical Segmentation Decathlon Task 10 (Colon Cancer)*.
4. **KITS (44 cases):** Arterial/venous phase CT scans from the *2019 Kidney Tumor Segmentation Challenge (KiTS19)*.
5. **CERVIX (41 cases):** Pelvic CT scans acquired for cervical cancer radiotherapy planning.
6. **CLINIC (103 cases):** Post-operative clinical pelvic CT scans containing **metallic implants and fixation screws** from pelvic trauma/fracture cases.
7. **CLINIC-metal (14 cases):** Dedicated clinical test cohort exhibiting severe metal streak artifacts.

## 2. Label Generation Protocol (How Labels Were Made)
Four pelvic bone classes were annotated: **1 = Sacrum**, **2 = Left Hip Bone (Ilium, Ischium, Pubis)**, **3 = Right Hip Bone**, and **4 = Lumbar Spine (L1–L5 vertebrae within FOV)**.
- **Semi-Automated Iterative Pipeline:** Because manual 3D voxel-level annotation of >1,100 CT volumes is prohibitively time-consuming, the authors implemented a **human-in-the-loop iterative active learning workflow**:
  1. Initial coarse bone masks were generated via intensity thresholding and morphological operations, followed by manual slice-by-slice refinement on a small seed set (~20–30 scans).
  2. A preliminary 3D CNN was trained on this seed set to generate automated predictions on unlabeled volumes.
  3. Trained annotators and experienced radiologists manually inspected and corrected boundary errors—focusing on the sacroiliac joints, hip joints (acetabulum vs. femoral head), and metal-artifact regions—before adding verified cases back into the training pool.
  4. This iterative cycle was repeated across all 7 sub-datasets until voxel-level anatomical accuracy was confirmed.

## 3. Baseline Models & Results
- **Baseline Architecture:** The authors benchmarked **3D nnU-Net** (2D, 3D low-resolution, and 3D full-resolution cascade models) as the primary reference framework.
- **Key Baseline Performance (Dice Similarity Coefficient - DSC):**
  - Across standard public cohorts (*Abdomen, COLONOG, MSD-T10, KITS*), 3D nnU-Net achieved **~0.96–0.98 DSC** on the sacrum, left hip bone, and right hip bone.
  - On clinical trauma cohorts containing metal implants (*CLINIC* and *CLINIC-metal*), accuracy dropped noticeably (**~0.88–0.93 DSC**), largely caused by high-attenuation metal streak artifacts obscuring cortical bone edges and inducing false-positive bone predictions near implants.
- **Relevance to Current Study:** While 3D nnU-Net achieves near-human accuracy on standard adult pelvic CT, domain shifts—such as unseen scanner protocols, metal artifacts, or unossified pediatric cartilage—cause localized segmentation failures that require systematic cross-domain evaluation.
