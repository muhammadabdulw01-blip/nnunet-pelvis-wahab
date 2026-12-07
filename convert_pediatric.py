import argparse
import csv
import json
import random
import re
import subprocess
from pathlib import Path

try:
    import pydicom
except ImportError:
    pydicom = None


AGE_BINS = [
    ("0-2y", 0.0, 2.999),
    ("3-6y", 3.0, 6.999),
    ("7-11y", 7.0, 11.999),
    ("12-16y", 12.0, 16.999),
]


def parse_dicom_age_years(age_str: str):
    """Convert DICOM PatientAge string (e.g., '005Y', '018M', '045D') into float years."""
    if not age_str:
        return None
    match = re.match(r"^(\d+)([YMWD])$", str(age_str).strip().upper())
    if not match:
        return None
    val = float(match.group(1))
    unit = match.group(2)
    if unit == "Y":
        return round(val, 3)
    if unit == "M":
        return round(val / 12.0, 3)
    if unit == "W":
        return round(val / 52.1429, 3)
    if unit == "D":
        return round(val / 365.25, 3)
    return None


def assign_age_bin(age_years):
    if age_years is None:
        return "UNKNOWN"
    for label, low, high in AGE_BINS:
        if low <= age_years <= high:
            return label
    return "OUT_OF_RANGE"


def load_external_metadata(meta_csv_path: Path):
    """Optional lookup of subject_id -> age_years from TCIA clinical metadata CSV."""
    age_map = {}
    if not meta_csv_path or not meta_csv_path.exists():
        return age_map
    with open(meta_csv_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            subj = (
                row.get("Subject ID")
                or row.get("PatientID")
                or row.get("subject_id")
                or row.get("Case_ID")
                or ""
            ).strip()
            raw_age = (
                row.get("Age")
                or row.get("Age (years)")
                or row.get("PatientAge")
                or row.get("age_years")
                or ""
            ).strip()
            if not subj or not raw_age:
                continue
            try:
                age_map[subj] = float(raw_age)
            except ValueError:
                parsed = parse_dicom_age_years(raw_age)
                if parsed is not None:
                    age_map[subj] = parsed
    return age_map


def find_ct_series_dirs(dicom_root: Path):
    """Find leaf directories containing CT DICOM files (excluding RTSTRUCT/SEG folders)."""
    series_dirs = []
    for folder in sorted(dicom_root.rglob("*")):
        if not folder.is_dir():
            continue
        dcm_files = sorted(folder.glob("*.dcm"))
        if len(dcm_files) < 20:
            # Skip single-file RTSTRUCT/SEG folders; pelvic CT series contain multi-slice stacks
            continue
        series_dirs.append((folder, dcm_files[0]))
    return series_dirs


def main():
    parser = argparse.ArgumentParser(
        description="Convert Pediatric-CT-SEG DICOM series to nnU-Net input NIfTI and sample 20 age-stratified cases."
    )
    parser.add_argument(
        "--dicom_src",
        type=str,
        required=True,
        help="Root directory of Pediatric-CT-SEG downloaded via NBIA Data Retriever.",
    )
    parser.add_argument(
        "--nifti_dst",
        type=str,
        required=True,
        help="Destination directory for nnU-Net inference input NIfTI files (*_0000.nii.gz).",
    )
    parser.add_argument(
        "--metadata_csv",
        type=str,
        default=None,
        help="Optional TCIA clinical metadata CSV mapping Subject ID to patient age.",
    )
    parser.add_argument(
        "--splits_dir",
        type=str,
        default="splits",
        help="Directory to save pediatric_manifest.csv and pediatric_20_stratified.json.",
    )
    parser.add_argument(
        "--max_cases",
        type=int,
        default=None,
        help="Optional limit on number of cases to convert (e.g., 100 if GPU time is limited).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducible age-stratified selection of 20 cases.",
    )
    args = parser.parse_args()

    dicom_root = Path(args.dicom_src)
    nifti_dst = Path(args.nifti_dst)
    splits_dir = Path(args.splits_dir)
    nifti_dst.mkdir(parents=True, exist_ok=True)
    splits_dir.mkdir(parents=True, exist_ok=True)

    meta_age_map = load_external_metadata(Path(args.metadata_csv)) if args.metadata_csv else {}
    series_list = find_ct_series_dirs(dicom_root)

    if not series_list:
        print(f"[WARNING] No multi-slice DICOM series found under {dicom_root}")
        return

    manifest_rows = []
    converted_count = 0

    for series_dir, sample_dcm in series_list:
        if args.max_cases is not None and converted_count >= args.max_cases:
            break

        patient_id = series_dir.parent.parent.name
        age_years = None
        modality = "CT"

        if pydicom is not None:
            ds = pydicom.dcmread(str(sample_dcm), stop_before_pixels=True)
            modality = str(getattr(ds, "Modality", "CT")).upper()
            if modality != "CT":
                continue
            patient_id = str(getattr(ds, "PatientID", patient_id)).strip()
            age_years = parse_dicom_age_years(getattr(ds, "PatientAge", None))

        if age_years is None and patient_id in meta_age_map:
            age_years = meta_age_map[patient_id]

        safe_id = re.sub(r"[^A-Za-z0-9_-]", "_", patient_id)
        case_id = f"ped_{safe_id}_{converted_count:03d}"
        temp_out = nifti_dst / f"_tmp_{case_id}"
        temp_out.mkdir(parents=True, exist_ok=True)

        cmd = [
            "dcm2niix",
            "-z",
            "y",
            "-f",
            f"{case_id}_0000",
            "-o",
            str(temp_out),
            str(series_dir),
        ]
        subprocess.run(cmd, check=True)

        generated = sorted(temp_out.glob("*.nii.gz"))
        if generated:
            # Keep largest NIfTI volume if multiple series fragments exist
            largest_nii = max(generated, key=lambda p: p.stat().st_size)
            final_path = nifti_dst / f"{case_id}_0000.nii.gz"
            largest_nii.replace(final_path)
            for leftover in temp_out.glob("*"):
                leftover.unlink()
            temp_out.rmdir()

            age_bin = assign_age_bin(age_years)
            manifest_rows.append(
                {
                    "case_id": case_id,
                    "patient_id": patient_id,
                    "age_years": age_years if age_years is not None else "",
                    "age_bin": age_bin,
                    "nifti_file": final_path.name,
                    "dicom_series_dir": str(series_dir),
                }
            )
            converted_count += 1

    # Save full pediatric manifest
    manifest_csv = splits_dir / "pediatric_manifest.csv"
    with open(manifest_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "case_id",
                "patient_id",
                "age_years",
                "age_bin",
                "nifti_file",
                "dicom_series_dir",
            ],
        )
        writer.writeheader()
        writer.writerows(manifest_rows)

    # Sample 20 cases stratified by age (5 each in 0-2, 3-6, 7-11, 12-16 years)
    rng = random.Random(args.seed)
    selected_20 = {}
    for bin_label, _, _ in AGE_BINS:
        candidates = [r for r in manifest_rows if r["age_bin"] == bin_label]
        rng.shuffle(candidates)
        selected_20[bin_label] = candidates[:5]

    stratified_json = splits_dir / "pediatric_20_stratified.json"
    with open(stratified_json, "w", encoding="utf-8") as f:
        json.dump(selected_20, f, indent=2)

    print(f"Converted {converted_count} pediatric CT scans to {nifti_dst}.")
    print(f"Saved full manifest to {manifest_csv} and 20-case stratified list to {stratified_json}.")


if __name__ == "__main__":
    main()
