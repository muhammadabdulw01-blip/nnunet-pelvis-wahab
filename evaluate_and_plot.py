import argparse
import json
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

LABEL_MAP = {
    "1": "Sacrum",
    "2": "Left Hip Bone",
    "3": "Right Hip Bone",
    "4": "Lumbar Spine",
}


def parse_summary_json(summary_path: Path, experiment_name: str) -> pd.DataFrame:
    """Parse nnUNetv2_evaluate_folder summary.json into a clean per-case, per-label DataFrame."""
    with open(summary_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    rows = []
    metric_per_case = data.get("metric_per_case", [])
    for entry in metric_per_case:
        pred_file = entry.get("prediction_file", "")
        case_id = Path(pred_file).name.replace(".nii.gz", "")
        metrics = entry.get("metrics", {})
        for label_id, label_name in LABEL_MAP.items():
            if label_id in metrics:
                m = metrics[label_id]
                rows.append({
                    "experiment": experiment_name,
                    "case_id": case_id,
                    "label_id": int(label_id),
                    "anatomy": label_name,
                    "dice": m.get("Dice"),
                    "hd95": m.get("HD95"),
                })
    return pd.DataFrame(rows)


def summarize_experiment(df: pd.DataFrame) -> pd.DataFrame:
    """Compute mean and standard deviation of Dice and HD95 per anatomical structure."""
    summary = (
        df.groupby(["experiment", "label_id", "anatomy"], as_index=False)
        .agg(
            n_cases=("case_id", "nunique"),
            dice_mean=("dice", "mean"),
            dice_std=("dice", "std"),
            hd95_mean=("hd95", "mean"),
            hd95_std=("hd95", "std"),
        )
        .sort_values(["experiment", "label_id"])
    )
    return summary


def plot_dice_vs_age(ped_df: pd.DataFrame, age_csv: Path, out_fig: Path):
    """Plot Dice Similarity Coefficient against patient age across pediatric bone labels."""
    meta = pd.read_csv(age_csv)
    merged = pd.merge(ped_df, meta, on="case_id", how="inner")
    if merged.empty:
        print("[WARNING] No matching case_ids between pediatric summary.json and age metadata CSV.")
        return

    # Filter to pelvic bones evaluated in Experiment 3 (Sacrum, Left Hip, Right Hip)
    pelvic_only = merged[merged["label_id"].isin([1, 2, 3])].copy()

    sns.set_theme(style="whitegrid", context="talk")
    fig, ax = plt.subplots(figsize=(10, 6))

    sns.scatterplot(
        data=pelvic_only,
        x="age_years",
        y="dice",
        hue="anatomy",
        style="anatomy",
        s=90,
        alpha=0.85,
        ax=ax,
    )
    sns.regplot(
        data=pelvic_only,
        x="age_years",
        y="dice",
        scatter=False,
        color="black",
        line_kws={"linestyle": "--", "linewidth": 1.5, "label": "Overall Linear Trend"},
        ax=ax,
    )

    ax.set_title("Adult-Trained nnU-Net Performance on Pediatric Pelvic CT vs. Age", fontsize=14, fontweight="bold")
    ax.set_xlabel("Patient Age (Years)", fontsize=12)
    ax.set_ylabel("Dice Similarity Coefficient (DSC)", fontsize=12)
    ax.set_ylim(0.0, 1.05)
    ax.set_xlim(-0.5, 17.0)
    ax.legend(title="Anatomical Structure", frameon=True)

    plt.tight_layout()
    plt.savefig(out_fig, dpi=300)
    plt.close()
    print(f"Saved Dice-vs-Age plot to {out_fig}")


def main():
    parser = argparse.ArgumentParser(description="Evaluate nnU-Net summary.json files and generate tables/plots.")
    parser.add_argument("--exp1_summary", type=str, default=None, help="Path to Experiment 1 summary.json")
    parser.add_argument("--exp2_summary", type=str, default=None, help="Path to Experiment 2 summary.json")
    parser.add_argument("--exp3_summary", type=str, default=None, help="Path to Experiment 3 summary.json")
    parser.add_argument("--pediatric_ages", type=str, default=None, help="CSV with columns: case_id, age_years")
    parser.add_argument("--out_dir", type=str, default="results", help="Output directory for CSV tables and figures")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    all_dfs = []
    if args.exp1_summary and Path(args.exp1_summary).exists():
        all_dfs.append(parse_summary_json(Path(args.exp1_summary), "Exp1_InDistribution"))
    if args.exp2_summary and Path(args.exp2_summary).exists():
        all_dfs.append(parse_summary_json(Path(args.exp2_summary), "Exp2_UnseenHospital_CLINIC"))
    if args.exp3_summary and Path(args.exp3_summary).exists():
        df_exp3 = parse_summary_json(Path(args.exp3_summary), "Exp3_Pediatric_20Cases")
        all_dfs.append(df_exp3)
        if args.pediatric_ages and Path(args.pediatric_ages).exists():
            plot_dice_vs_age(df_exp3, Path(args.pediatric_ages), out_dir / "exp3_dice_vs_age.png")

    if not all_dfs:
        print("No valid summary.json files provided yet. Run nnUNetv2_evaluate_folder first.")
        return

    combined = pd.concat(all_dfs, ignore_index=True)
    combined.to_csv(out_dir / "all_experiments_per_case_metrics.csv", index=False)

    summary_table = summarize_experiment(combined)
    summary_table.to_csv(out_dir / "experiments_summary_table.csv", index=False)
    print(summary_table.to_string(index=False))


if __name__ == "__main__":
    main()
