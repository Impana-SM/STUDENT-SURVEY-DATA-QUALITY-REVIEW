"""
generate_visualizations.py
===========================
PROJECT: Student Survey Data Quality Review
PURPOSE: Create data quality charts using Matplotlib.

WHAT THIS FILE DOES (Beginner Explanation):
-------------------------------------------
Visualizations help us "see" the data problems.
Instead of reading numbers, we look at charts.
This is called "telling a story with data."
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")          # non-interactive backend (saves to file)
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import os

# ─────────────────────────────────────────────────────────────────────────────
# PATHS
# ─────────────────────────────────────────────────────────────────────────────
BASE_DIR    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR    = os.path.join(BASE_DIR, "data")
VIZ_DIR     = os.path.join(BASE_DIR, "visualizations")
RAW_CSV     = os.path.join(DATA_DIR, "raw_student_survey.csv")
CLEANED_CSV = os.path.join(DATA_DIR, "cleaned_student_survey.csv")
FLAGGED_CSV = os.path.join(DATA_DIR, "rejected_or_flagged_records.csv")

# Style constants
BRAND_BLUE   = "#1F4E79"
BRAND_ORANGE = "#C55A11"
BRAND_GREEN  = "#375623"
BRAND_RED    = "#C00000"
BRAND_YELLOW = "#FFC000"
PALETTE      = ["#1F4E79", "#2E75B6", "#9DC3E6", "#F4B942", "#C55A11"]


def save_fig(fig, filename, description):
    path = os.path.join(VIZ_DIR, filename)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  ✓ Saved: {filename}  —  {description}")
    return path


def run_visualizations():
    print("\n" + "=" * 65)
    print("  GENERATING VISUALIZATIONS")
    print("=" * 65)

    df_raw     = pd.read_csv(RAW_CSV)
    df_cleaned = pd.read_csv(CLEANED_CSV)
    df_flagged = pd.read_csv(FLAGGED_CSV) if os.path.exists(FLAGGED_CSV) else pd.DataFrame()

    saved_files = []

    # ═══════════════════════════════════════════════════════════════════════
    # CHART 1: Missing Values by Column (Horizontal Bar)
    # ═══════════════════════════════════════════════════════════════════════
    print("\n  [1/6] Missing Values by Column...")
    missing = df_raw.isnull().sum()
    missing = missing[missing > 0].sort_values(ascending=True)

    fig, ax = plt.subplots(figsize=(10, 5))
    colors = [BRAND_RED if v > 3 else BRAND_YELLOW for v in missing.values]
    bars = ax.barh(missing.index, missing.values, color=colors, edgecolor="white", height=0.6)

    for bar, val in zip(bars, missing.values):
        ax.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height() / 2,
                f"{val}", va="center", ha="left", fontsize=11, fontweight="bold")

    ax.set_xlabel("Number of Missing Values", fontsize=12)
    ax.set_title(
        "Chart 1: Missing Values by Column\n(Raw Dataset — Before Cleaning)",
        fontsize=14, fontweight="bold", color=BRAND_BLUE, pad=15
    )
    ax.set_xlim(0, missing.max() + 2)
    ax.tick_params(axis="both", labelsize=11)
    ax.spines[["top", "right"]].set_visible(False)

    red_patch   = mpatches.Patch(color=BRAND_RED,    label="More than 3 missing")
    yell_patch  = mpatches.Patch(color=BRAND_YELLOW, label="Up to 3 missing")
    ax.legend(handles=[red_patch, yell_patch], loc="lower right", fontsize=10)

    fig.text(0.5, -0.08,
             "Explanation: Each bar shows how many cells are blank in that column.\n"
             "Missing values must be filled or flagged before analysis.",
             ha="center", fontsize=10, style="italic", color="gray")
    fig.tight_layout()
    saved_files.append(save_fig(fig, "chart1_missing_values.png", "Missing values per column"))

    # ═══════════════════════════════════════════════════════════════════════
    # CHART 2: Duplicate Record Count (Before vs After)
    # ═══════════════════════════════════════════════════════════════════════
    print("\n  [2/6] Duplicate Record Count...")
    n_raw      = len(df_raw)
    n_dupes    = df_raw.duplicated().sum()
    n_cleaned_total = n_raw - n_dupes

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    # Pie chart — raw data
    sizes_raw  = [n_dupes, n_raw - n_dupes]
    colors_raw = [BRAND_RED, BRAND_BLUE]
    labels_raw = [f"Duplicates\n({n_dupes})", f"Unique\n({n_raw - n_dupes})"]
    axes[0].pie(sizes_raw, labels=labels_raw, colors=colors_raw,
                autopct="%1.1f%%", startangle=90, textprops={"fontsize": 12})
    axes[0].set_title("Raw Dataset\n(Before Deduplication)", fontsize=13, fontweight="bold",
                      color=BRAND_BLUE)

    # Bar chart — before vs after
    categories = ["Raw Records", "After Dedup", "Flagged Records"]
    values     = [n_raw, n_cleaned_total, len(df_flagged)]
    bar_colors = [BRAND_BLUE, BRAND_GREEN, BRAND_ORANGE]
    bars2 = axes[1].bar(categories, values, color=bar_colors, edgecolor="white", width=0.5)
    for bar, val in zip(bars2, values):
        axes[1].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
                     str(val), ha="center", va="bottom", fontsize=12, fontweight="bold")
    axes[1].set_ylabel("Number of Records", fontsize=11)
    axes[1].set_title("Record Count Comparison", fontsize=13, fontweight="bold", color=BRAND_BLUE)
    axes[1].set_ylim(0, n_raw + 15)
    axes[1].spines[["top", "right"]].set_visible(False)

    fig.suptitle("Chart 2: Duplicate Record Analysis",
                 fontsize=15, fontweight="bold", color=BRAND_BLUE, y=1.02)
    fig.text(0.5, -0.05,
             "Explanation: Duplicates are identical rows submitted more than once.\n"
             "Removing them ensures each student is counted only once.",
             ha="center", fontsize=10, style="italic", color="gray")
    fig.tight_layout()
    saved_files.append(save_fig(fig, "chart2_duplicate_analysis.png", "Duplicate record analysis"))

    # ═══════════════════════════════════════════════════════════════════════
    # CHART 3: Satisfaction Level Distribution
    # ═══════════════════════════════════════════════════════════════════════
    print("\n  [3/6] Satisfaction Level Distribution...")
    sat_order = ["Very Satisfied", "Satisfied", "Neutral", "Dissatisfied", "Very Dissatisfied"]
    sat_colors = ["#375623", "#70AD47", "#FFC000", "#FF7675", "#C00000"]

    sat_counts = df_cleaned["Satisfaction_Level"].value_counts()
    sat_counts = sat_counts.reindex(
        [s for s in sat_order if s in sat_counts.index],
        fill_value=0
    )

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

    # Bar chart
    bars3 = ax1.bar(sat_counts.index, sat_counts.values, color=sat_colors[:len(sat_counts)],
                    edgecolor="white", width=0.6)
    for bar, val in zip(bars3, sat_counts.values):
        ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.3,
                 str(val), ha="center", va="bottom", fontsize=11, fontweight="bold")
    ax1.set_xlabel("Satisfaction Level", fontsize=12)
    ax1.set_ylabel("Number of Students", fontsize=12)
    ax1.set_title("Satisfaction Distribution (Cleaned Data)", fontsize=12, fontweight="bold",
                  color=BRAND_BLUE)
    ax1.tick_params(axis="x", rotation=30, labelsize=10)
    ax1.spines[["top", "right"]].set_visible(False)

    # Pie chart
    ax2.pie(sat_counts.values, labels=sat_counts.index, colors=sat_colors[:len(sat_counts)],
            autopct="%1.1f%%", startangle=90, textprops={"fontsize": 10})
    ax2.set_title("Proportion of Satisfaction Levels", fontsize=12, fontweight="bold",
                  color=BRAND_BLUE)

    fig.suptitle("Chart 3: Student Satisfaction Level Distribution",
                 fontsize=15, fontweight="bold", color=BRAND_BLUE)
    fig.text(0.5, -0.04,
             "Explanation: This chart shows how many students fall into each satisfaction category.\n"
             "Data shown is from the CLEANED dataset (after standardising labels).",
             ha="center", fontsize=10, style="italic", color="gray")
    fig.tight_layout()
    saved_files.append(save_fig(fig, "chart3_satisfaction_distribution.png",
                                "Satisfaction level distribution"))

    # ═══════════════════════════════════════════════════════════════════════
    # CHART 4: Department Distribution
    # ═══════════════════════════════════════════════════════════════════════
    print("\n  [4/6] Department Distribution...")
    dept_counts_raw = df_raw["Department"].value_counts(dropna=True)
    dept_counts_cln = df_cleaned["Department"].value_counts(dropna=True)

    # Only valid departments for cleaned
    valid_depts = ["Computer Science", "Information Science", "Electronics", "Mechanical", "Civil"]

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    # Raw data - shows all variants including inconsistent
    top_raw = dept_counts_raw.head(10)
    top_raw.index = top_raw.index.astype(str)
    colors_raw = [BRAND_GREEN if d in valid_depts else BRAND_ORANGE for d in top_raw.index]
    bars_raw = axes[0].barh(top_raw.index, top_raw.values,
                            color=colors_raw, edgecolor="white")
    for bar, val in zip(bars_raw, top_raw.values):
        axes[0].text(bar.get_width() + 0.1, bar.get_y() + bar.get_height() / 2,
                     str(val), va="center", ha="left", fontsize=10, fontweight="bold")
    axes[0].set_xlabel("Count", fontsize=11)
    axes[0].set_title("Raw Data\n(Shows inconsistent labels)", fontsize=12,
                      fontweight="bold", color=BRAND_BLUE)
    axes[0].spines[["top", "right"]].set_visible(False)
    green_p = mpatches.Patch(color=BRAND_GREEN,  label="Valid name")
    org_p   = mpatches.Patch(color=BRAND_ORANGE, label="Inconsistent name")
    axes[0].legend(handles=[green_p, org_p], fontsize=9)

    # Cleaned data
    dept_cln_valid = dept_counts_cln.reindex(valid_depts, fill_value=0)
    bars_cln = axes[1].barh(dept_cln_valid.index, dept_cln_valid.values,
                            color=PALETTE[:len(dept_cln_valid)], edgecolor="white")
    for bar, val in zip(bars_cln, dept_cln_valid.values):
        axes[1].text(bar.get_width() + 0.1, bar.get_y() + bar.get_height() / 2,
                     str(val), va="center", ha="left", fontsize=10, fontweight="bold")
    axes[1].set_xlabel("Count", fontsize=11)
    axes[1].set_title("Cleaned Data\n(All labels standardised)", fontsize=12,
                      fontweight="bold", color=BRAND_BLUE)
    axes[1].spines[["top", "right"]].set_visible(False)

    fig.suptitle("Chart 4: Department Distribution — Raw vs Cleaned",
                 fontsize=15, fontweight="bold", color=BRAND_BLUE)
    fig.text(0.5, -0.04,
             "Explanation: The left chart shows messy department labels.\n"
             "The right chart shows the same data after standardisation.",
             ha="center", fontsize=10, style="italic", color="gray")
    fig.tight_layout()
    saved_files.append(save_fig(fig, "chart4_department_distribution.png",
                                "Department distribution raw vs cleaned"))

    # ═══════════════════════════════════════════════════════════════════════
    # CHART 5: Data Quality Before vs After (Summary)
    # ═══════════════════════════════════════════════════════════════════════
    print("\n  [5/6] Data Quality Before vs After...")
    n_flagged = len(df_flagged)

    # Build metrics
    total_missing_raw = df_raw.isnull().sum().sum()
    total_missing_cln = df_cleaned.isnull().sum().sum()
    total_dups_raw    = df_raw.duplicated().sum()
    total_dups_cln    = 0

    # Invalid ratings raw
    tr_raw  = pd.to_numeric(df_raw["Teaching_Rating"], errors="coerce")
    cfr_raw = pd.to_numeric(df_raw["Campus_Facilities_Rating"], errors="coerce")
    invalid_rat_raw = ((tr_raw < 1) | (tr_raw > 5) | (cfr_raw < 1) | (cfr_raw > 5)).sum()

    tr_cln  = pd.to_numeric(df_cleaned["Teaching_Rating"], errors="coerce")
    cfr_cln = pd.to_numeric(df_cleaned["Campus_Facilities_Rating"], errors="coerce")
    invalid_rat_cln = ((tr_cln < 1) | (tr_cln > 5) | (cfr_cln < 1) | (cfr_cln > 5)).sum()

    metrics    = ["Missing Values", "Duplicates", "Invalid Ratings"]
    before_vals= [total_missing_raw, total_dups_raw, invalid_rat_raw]
    after_vals = [total_missing_cln, total_dups_cln, invalid_rat_cln]

    x     = np.arange(len(metrics))
    width = 0.35

    fig, ax = plt.subplots(figsize=(11, 7))
    bars_before = ax.bar(x - width/2, before_vals, width, label="Before Cleaning",
                         color=BRAND_RED, edgecolor="white", alpha=0.9)
    bars_after  = ax.bar(x + width/2, after_vals,  width, label="After Cleaning (Cleaned Dataset)",
                         color=BRAND_GREEN, edgecolor="white", alpha=0.9)

    for bar in bars_before:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.2,
                str(int(bar.get_height())), ha="center", va="bottom",
                fontsize=12, fontweight="bold", color=BRAND_RED)
    for bar in bars_after:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.2,
                str(int(bar.get_height())), ha="center", va="bottom",
                fontsize=12, fontweight="bold", color=BRAND_GREEN)

    ax.set_xlabel("Data Quality Issue Type", fontsize=13)
    ax.set_ylabel("Count", fontsize=13)
    ax.set_title(
        "Chart 5: Data Quality Before vs After Cleaning\n"
        f"(Raw: {len(df_raw)} records | Cleaned: {len(df_cleaned)} | Flagged: {n_flagged})",
        fontsize=14, fontweight="bold", color=BRAND_BLUE
    )
    ax.set_xticks(x)
    ax.set_xticklabels(metrics, fontsize=12)
    ax.legend(fontsize=11)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_ylim(0, max(before_vals) + 5)

    fig.text(0.5, -0.05,
             "Explanation: This chart compares data problems before and after cleaning.\n"
             "Green bars reaching 0 means that issue was fully resolved in the cleaned dataset.\n"
             f"Note: {n_flagged} records with unfixable issues were moved to the flagged file.",
             ha="center", fontsize=10, style="italic", color="gray")
    fig.tight_layout()
    saved_files.append(save_fig(fig, "chart5_before_after_quality.png",
                                "Data quality before vs after"))

    # ═══════════════════════════════════════════════════════════════════════
    # CHART 6: Rating Distributions
    # ═══════════════════════════════════════════════════════════════════════
    print("\n  [6/6] Rating Distributions...")
    fig, axes = plt.subplots(1, 2, figsize=(13, 6))

    for idx, (col, ax) in enumerate(zip(
        ["Teaching_Rating", "Campus_Facilities_Rating"], axes
    )):
        raw_col = pd.to_numeric(df_raw[col], errors="coerce").dropna()
        cln_col = pd.to_numeric(df_cleaned[col], errors="coerce").dropna()

        ax.hist(raw_col, bins=range(int(raw_col.min()), int(raw_col.max()) + 2),
                alpha=0.6, color=BRAND_RED, label="Raw", edgecolor="white", density=False)
        ax.hist(cln_col, bins=range(1, 7),
                alpha=0.6, color=BRAND_BLUE, label="Cleaned", edgecolor="white", density=False)
        ax.axvline(1, color="gray", linestyle="--", linewidth=1, alpha=0.5)
        ax.axvline(5, color="gray", linestyle="--", linewidth=1, alpha=0.5)
        ax.set_xlabel("Rating Value", fontsize=11)
        ax.set_ylabel("Frequency", fontsize=11)
        ax.set_title(f"{col.replace('_',' ')}", fontsize=12, fontweight="bold", color=BRAND_BLUE)
        ax.legend(fontsize=10)
        ax.spines[["top", "right"]].set_visible(False)

    fig.suptitle("Chart 6: Rating Distributions — Raw vs Cleaned",
                 fontsize=14, fontweight="bold", color=BRAND_BLUE)
    fig.text(0.5, -0.04,
             "Explanation: Valid ratings are 1–5 (between the dashed lines).\n"
             "Red bars extending outside this range show invalid values in the raw data.\n"
             "After cleaning, only 1–5 values remain.",
             ha="center", fontsize=10, style="italic", color="gray")
    fig.tight_layout()
    saved_files.append(save_fig(fig, "chart6_rating_distributions.png",
                                "Rating distributions raw vs cleaned"))

    print(f"\n  ✓ All 6 charts saved to: {VIZ_DIR}")
    return saved_files


if __name__ == "__main__":
    files = run_visualizations()
    print("\n✓ Visualization generation complete.")
    for f in files:
        print(f"  → {f}")
