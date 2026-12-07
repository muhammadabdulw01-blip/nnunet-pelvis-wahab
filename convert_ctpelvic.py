import argparse
import json
import shutil
from pathlib import Path


def parse_args():
    parser = argparse.ArgumentParser(
        description="Convert CTPelvic1K sub-datasets into nnU-Net v2 Dataset101_CTPelvic format."
    )
    parser.add_argument(
        "--src",
        type=str,
        required=True,
        help="Path to extracted CTPelvic1K root folder containing image and mask directories.",
    )
    parser.add_argument(
        "--dst",
        type=str,
        required=True,
        help="Destination path for Dataset101_CTPelvic (e.g., $nnUNet_raw/Dataset101_CTPelvic).",
    )
    parser.add_argument(
        "--held_out",
        type=str,
        default="CLINIC",
        help="Sub-dataset prefix to hold out for Experiment 2 external testing (default: CLINIC).",
    )
    parser.add_argument(
        "--max_train_cases",
        type=int,
        default=None,
        help="Optional cap on training cases for low-storage cloud environments (default: None = use all).",
    )
    return parser.parse_args()


def identify_subdataset(filename: str) -> str:
    """Infer sub-dataset source name from CTPelvic1K filename conventions."""
    upper = filename.upper()
    for prefix in ["CLINIC-METAL", "CLINIC", "COLONOG", "MSD-T10", "KITS", "CERVIX", "ABDOMEN"]:
        if prefix in upper:
            return prefix
    return "UNKNOWN"


def main():
    args = parse_args()
    src_dir = Path(args.src)
    dst_dir = Path(args.dst)

    images_tr = dst_dir / "imagesTr"
    labels_tr = dst_dir / "labelsTr"
    images_ts_ext = dst_dir / "imagesTs_external"
    labels_ts_ext = dst_dir / "labelsTs_external"

    for folder in [images_tr, labels_tr, images_ts_ext, labels_ts_ext]:
        folder.mkdir(parents=True, exist_ok=True)

    all_nii = sorted(src_dir.rglob("*.nii.gz"))
    image_files = [f for f in all_nii if "mask" not in f.name.lower() and "label" not in f.name.lower()]
    mask_lookup = {
        f.name.replace("_mask", "").replace("_label", ""): f
        for f in all_nii
        if "mask" in f.name.lower() or "label" in f.name.lower()
    }

    train_records = []
    held_out_records = []
    subdataset_counts = {}

    for img_path in image_files:
        base_key = img_path.name
        if base_key not in mask_lookup:
            alt_key = img_path.name.replace("_data.nii.gz", ".nii.gz")
            if alt_key in mask_lookup:
                mask_path = mask_lookup[alt_key]
            else:
                print(f"[WARNING] No matching mask found for {img_path.name}, skipping.")
                continue
        else:
            mask_path = mask_lookup[base_key]

        source_group = identify_subdataset(img_path.name)
        subdataset_counts[source_group] = subdataset_counts.get(source_group, 0) + 1

        clean_stem = img_path.name.replace(".nii.gz", "").replace("_data", "")
        case_id = f"pelvis_{clean_stem}"

        if source_group == args.held_out.upper():
            shutil.copy2(img_path, images_ts_ext / f"{case_id}_0000.nii.gz")
            shutil.copy2(mask_path, labels_ts_ext / f"{case_id}.nii.gz")
            held_out_records.append({"case_id": case_id, "source": source_group, "orig_file": img_path.name})
        else:
            if args.max_train_cases is not None and len(train_records) >= args.max_train_cases:
                continue
            shutil.copy2(img_path, images_tr / f"{case_id}_0000.nii.gz")
            shutil.copy2(mask_path, labels_tr / f"{case_id}.nii.gz")
            train_records.append({"case_id": case_id, "source": source_group, "orig_file": img_path.name})

    dataset_json = {
        "channel_names": {"0": "CT"},
        "labels": {
            "background": 0,
            "sacrum": 1,
            "left_hip_bone": 2,
            "right_hip_bone": 3,
            "lumbar_spine": 4,
        },
        "numTraining": len(train_records),
        "file_ending": ".nii.gz",
        "held_out_external_cohort": args.held_out,
        "numExternalTest": len(held_out_records),
    }

    with open(dst_dir / "dataset.json", "w", encoding="utf-8") as f:
        json.dump(dataset_json, f, indent=2)

    manifest = {
        "subdataset_counts_found": subdataset_counts,
        "held_out_cohort": args.held_out,
        "training_cases": train_records,
        "external_test_cases": held_out_records,
    }
    with open(dst_dir / "conversion_manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    print(f"Conversion complete! Training cases: {len(train_records)} | Held-out ({args.held_out}): {len(held_out_records)}")


if __name__ == "__main__":
    main()
