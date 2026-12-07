import argparse
import csv
import json
from pathlib import Path
import numpy as np

try:
    import nibabel as nib
except ImportError:
    raise ImportError("Please install nibabel first: pip install nibabel")


def identify_subdataset(filename: str) -> str:
    """Infer CTPelvic1K sub-dataset source from filename conventions."""
    upper = filename.upper()
    for prefix in [
        "CLINIC-METAL",
        "CLINIC",
        "COLONOG",
        "MSD-T10",
        "KITS",
        "CERVIX",
        "ABDOMEN",
    ]:
        if prefix in upper:
            return prefix
    return "UNKNOWN"


def main():
    parser = argparse.ArgumentParser(
        description="Inspect CTPelvic1K NIfTI volumes to extract case counts, voxel spacings, and image shapes for Task 0."
    )
    parser.add_argument(
        "--src",
        type=str,
        required=True,
        help="Path to CTPelvic1K root directory containing NIfTI images.",
    )
    parser.add_argument(
        "--out_dir",
        type=str,
        default="results",
        help="Directory to save summary CSV and JSON tables (default: results).",
    )
    args = parser.parse_args()

    src_dir = Path(args.src)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    nii_files = sorted(src_dir.rglob("*.nii.gz"))
    image_files = [
        f
        for f in nii_files
        if "mask" not in f.name.lower() and "label" not in f.name.lower()
    ]

    if not image_files:
        print(f"[WARNING] No CT image .nii.gz files found in {src_dir}")
        return

    grouped = {}
    per_case_rows = []

    for img_path in image_files:
        subdataset = identify_subdataset(img_path.name)
        img = nib.load(str(img_path))
        shape = tuple(int(x) for x in img.shape[:3])
        zooms = tuple(round(float(z), 4) for z in img.header.get_zooms()[:3])

        grouped.setdefault(subdataset, []).append(
            {"file": img_path.name, "shape": shape, "spacing": zooms}
        )
        per_case_rows.append(
            {
                "subdataset": subdataset,
                "filename": img_path.name,
                "dim_x": shape[0],
                "dim_y": shape[1],
                "dim_z": shape[2],
                "spacing_x_mm": zooms[0],
                "spacing_y_mm": zooms[1],
                "spacing_z_mm": zooms[2],
            }
        )

    # Write per-case CSV
    per_case_csv = out_dir / "ctpelvic1k_per_case_metadata.csv"
    with open(per_case_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "subdataset",
                "filename",
                "dim_x",
                "dim_y",
                "dim_z",
                "spacing_x_mm",
                "spacing_y_mm",
                "spacing_z_mm",
            ],
        )
        writer.writeheader()
        writer.writerows(per_case_rows)

    # Compute sub-dataset summary table (Task 0 requirement)
    summary_rows = []
    for subdataset, records in sorted(grouped.items()):
        shapes = np.array([r["shape"] for r in records])
        spacings = np.array([r["spacing"] for r in records])

        med_shape = tuple(int(np.median(shapes[:, i])) for i in range(3))
        min_shape = tuple(int(np.min(shapes[:, i])) for i in range(3))
        max_shape = tuple(int(np.max(shapes[:, i])) for i in range(3))

        med_sp = tuple(round(float(np.median(spacings[:, i])), 3) for i in range(3))
        min_sp = tuple(round(float(np.min(spacings[:, i])), 3) for i in range(3))
        max_sp = tuple(round(float(np.max(spacings[:, i])), 3) for i in range(3))

        summary_rows.append(
            {
                "subdataset": subdataset,
                "num_cases": len(records),
                "median_shape": f"{med_shape[0]}x{med_shape[1]}x{med_shape[2]}",
                "shape_range": f"{min_shape} to {max_shape}",
                "median_spacing_mm": f"{med_sp[0]}x{med_sp[1]}x{med_sp[2]}",
                "spacing_range_mm": f"{min_sp} to {max_sp}",
            }
        )

    summary_csv = out_dir / "task0_ctpelvic1k_subdataset_summary.csv"
    with open(summary_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "subdataset",
                "num_cases",
                "median_shape",
                "shape_range",
                "median_spacing_mm",
                "spacing_range_mm",
            ],
        )
        writer.writeheader()
        writer.writerows(summary_rows)

    with open(out_dir / "task0_ctpelvic1k_subdataset_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary_rows, f, indent=2)

    print(f"Inspected {len(image_files)} volumes across {len(grouped)} sub-datasets.")
    print(f"Saved Task 0 summary table to: {summary_csv}")


if __name__ == "__main__":
    main()
