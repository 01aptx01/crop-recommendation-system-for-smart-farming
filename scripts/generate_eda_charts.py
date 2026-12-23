"""Generate publication-grade EDA charts from the committed Stage 1 and Stage 2 datasets."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT_DIR / "data" / "processed"
RAW_YIELD_PATH = (
    ROOT_DIR
    / "data"
    / "raw"
    / "candidate_sources"
    / "246091r_crop_N_P_K_temperature_precipitation_humidity_soil_type_area_production.csv"
)
FIGURES_DIR = ROOT_DIR / "reports" / "figures"

FEATURES = ["n", "p", "k", "ph", "temperature", "rainfall", "humidity"]
FEATURE_LABELS = ["N", "P", "K", "pH", "Temp (°C)", "Rainfall (mm)", "Humidity (%)"]

NAVY = "#1E3A5F"
TEAL = "#2A9D8F"
AMBER = "#E9A94E"
CORAL = "#C97767"
SLATE = "#526275"
BG = "#FAFBFD"


def style_axis(ax: plt.Axes) -> None:
    ax.set_facecolor(BG)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#CBD5E1")
    ax.spines["bottom"].set_color("#CBD5E1")
    ax.tick_params(colors="#334155", labelsize=9)


def plot_crop_distribution(
    train_df: pd.DataFrame, val_df: pd.DataFrame, test_df: pd.DataFrame
) -> None:
    counts = pd.DataFrame(
        {
            "Train (70%)": train_df["label"].value_counts(),
            "Val (15%)": val_df["label"].value_counts(),
            "Test (15%)": test_df["label"].value_counts(),
        }
    ).fillna(0).astype(int)
    counts["total"] = counts.sum(axis=1)
    counts = counts.sort_values("total", ascending=True)

    fig, ax = plt.subplots(figsize=(10.5, 8.2), dpi=160)
    fig.patch.set_facecolor("white")
    style_axis(ax)

    labels = [name.title() for name in counts.index]
    y = np.arange(len(labels))
    left = np.zeros(len(labels))
    colors = [NAVY, TEAL, AMBER]

    for col, color in zip(["Train (70%)", "Val (15%)", "Test (15%)"], colors, strict=True):
        vals = counts[col].to_numpy()
        ax.barh(
            y,
            vals,
            left=left,
            color=color,
            label=col,
            height=0.72,
            edgecolor="white",
            linewidth=0.5,
        )
        left += vals

    for idx, total in enumerate(counts["total"].to_numpy()):
        ax.text(total + 3, idx, str(total), va="center", ha="left", fontsize=8, color="#334155")

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8.5)
    ax.set_xlabel("Number of observations", fontsize=10, color="#1E293B", labelpad=8)
    ax.set_title(
        "Stage 1 Crop Class Distribution Across Stratified Splits (n = 3,129, 28 classes)",
        fontsize=12.5,
        fontweight="bold",
        color="#0F172A",
        pad=14,
        loc="left",
    )
    ax.set_xlim(0, counts["total"].max() * 1.12)
    ax.grid(axis="x", linestyle="--", alpha=0.35, color="#94A3B8")
    ax.set_axisbelow(True)
    ax.legend(frameon=False, ncol=3, loc="lower right", fontsize=9)

    fig.tight_layout()
    out_path = FIGURES_DIR / "eda_crop_distribution.png"
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)

    min_crop = counts["total"].idxmin()
    max_crop = counts["total"].idxmax()
    print(
        f"STAGE1_CLASSES: count={len(counts)} total={int(counts['total'].sum())} "
        f"min={min_crop}:{int(counts.loc[min_crop, 'total'])} "
        f"max={max_crop}:{int(counts.loc[max_crop, 'total'])}"
    )
    print(f"SAVED: {out_path}")


def plot_feature_correlation_and_distributions(full_df: pd.DataFrame) -> None:
    corr = full_df[FEATURES].corr()
    fig, (ax_corr, ax_box) = plt.subplots(
        1, 2, figsize=(13.5, 5.6), dpi=160, gridspec_kw={"width_ratios": [1.1, 1.0]}
    )
    fig.patch.set_facecolor("white")

    im = ax_corr.imshow(corr.to_numpy(), cmap="RdBu_r", vmin=-1.0, vmax=1.0, aspect="auto")
    ax_corr.set_xticks(range(len(FEATURE_LABELS)))
    ax_corr.set_yticks(range(len(FEATURE_LABELS)))
    ax_corr.set_xticklabels(FEATURE_LABELS, rotation=30, ha="right", fontsize=9)
    ax_corr.set_yticklabels(FEATURE_LABELS, fontsize=9)
    ax_corr.set_title(
        "Pearson Feature Correlation Matrix", fontsize=11.5, fontweight="bold", pad=12
    )

    for i in range(len(FEATURES)):
        for j in range(len(FEATURES)):
            val = corr.iloc[i, j]
            text_color = "white" if abs(val) > 0.55 else "#0F172A"
            ax_corr.text(
                j, i, f"{val:.2f}", ha="center", va="center", color=text_color, fontsize=8.2
            )

    cbar = fig.colorbar(im, ax=ax_corr, fraction=0.046, pad=0.04)
    cbar.ax.tick_params(labelsize=8)

    # Right panel: standardized distributions with original-unit medians annotated
    style_axis(ax_box)
    standardized = []
    tick_labels = []
    for col, label in zip(FEATURES, FEATURE_LABELS, strict=True):
        series = full_df[col]
        std = series.std()
        z = (series - series.mean()) / (std if std > 0 else 1.0)
        standardized.append(z.to_numpy())
        tick_labels.append(f"{label}\n(med={series.median():.1f})")

    bp = ax_box.boxplot(
        standardized,
        orientation="horizontal",
        patch_artist=True,
        showfliers=False,
        widths=0.58,
        medianprops={"color": CORAL, "linewidth": 2},
        whiskerprops={"color": SLATE, "linewidth": 1.1},
        capprops={"color": SLATE, "linewidth": 1.1},
    )
    for patch in bp["boxes"]:
        patch.set_facecolor("#DCE7F3")
        patch.set_edgecolor(NAVY)
        patch.set_linewidth(1.0)

    ax_box.axvline(0, color="#94A3B8", linestyle="--", linewidth=1)
    ax_box.set_yticks(range(1, len(tick_labels) + 1))
    ax_box.set_yticklabels(tick_labels, fontsize=8.4)
    ax_box.set_xlabel(
        "Standardized value (z-score, outliers hidden)", fontsize=9.5, color="#1E293B"
    )
    ax_box.set_title("Feature Spread (with Raw Medians)", fontsize=11.5, fontweight="bold", pad=12)
    ax_box.grid(axis="x", linestyle="--", alpha=0.3, color="#94A3B8")
    ax_box.set_axisbelow(True)

    fig.suptitle(
        "Stage 1 Soil & Weather Feature Analysis (n = 3,129)",
        fontsize=13,
        fontweight="bold",
        color="#0F172A",
        y=1.01,
    )
    fig.tight_layout()
    out_path = FIGURES_DIR / "eda_feature_correlation_and_distributions.png"
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)

    best_pair = ("", "", 0.0)
    for i in range(len(FEATURES)):
        for j in range(i + 1, len(FEATURES)):
            r = float(corr.iloc[i, j])
            if abs(r) > abs(best_pair[2]):
                best_pair = (FEATURE_LABELS[i], FEATURE_LABELS[j], r)
    print(f"STAGE1_TOP_CORR: {best_pair[0]} vs {best_pair[1]} r={best_pair[2]:.3f}")
    print(f"SAVED: {out_path}")


def plot_yield_distribution() -> None:
    df = pd.read_csv(RAW_YIELD_PATH)
    df["production"] = pd.to_numeric(df["production"], errors="coerce")
    df["area"] = pd.to_numeric(df["area"], errors="coerce")
    valid = df.dropna(subset=["production", "area"]).copy()
    valid = valid[(valid["area"] > 0) & (valid["production"] > 0)]
    valid["yield"] = valid["production"] / valid["area"]

    log_yield = np.log10(valid["yield"])
    med = float(valid["yield"].median())
    p95 = float(valid["yield"].quantile(0.95))
    p99 = float(valid["yield"].quantile(0.99))

    fig, (ax_hist, ax_top) = plt.subplots(1, 2, figsize=(13.2, 5.2), dpi=160)
    fig.patch.set_facecolor("white")

    style_axis(ax_hist)
    ax_hist.hist(log_yield, bins=55, color=TEAL, alpha=0.86, edgecolor="white", linewidth=0.3)
    ax_hist.axvline(
        np.log10(med), color=NAVY, linestyle="--", linewidth=1.8, label=f"Median: {med:.2f}"
    )
    ax_hist.axvline(
        np.log10(p95), color=CORAL, linestyle="--", linewidth=1.8, label=f"P95: {p95:.2f}"
    )
    ax_hist.set_xlabel("log10(Yield = production / area)", fontsize=9.8, color="#1E293B")
    ax_hist.set_ylabel("Number of records", fontsize=9.8, color="#1E293B")
    ax_hist.set_title(
        "Log-Scale Yield Distribution (Heavy Right Skew)", fontsize=11.5, fontweight="bold", pad=11
    )
    ax_hist.grid(axis="y", linestyle="--", alpha=0.35, color="#94A3B8")
    ax_hist.set_axisbelow(True)
    ax_hist.legend(frameon=False, fontsize=9, loc="upper right")

    style_axis(ax_top)
    top_crops = valid["crop_names"].value_counts().head(12).sort_values(ascending=True)
    y = np.arange(len(top_crops))
    ax_top.barh(y, top_crops.to_numpy(), color=NAVY, height=0.72, alpha=0.9)
    for idx, val in enumerate(top_crops.to_numpy()):
        ax_top.text(val + 180, idx, f"{val:,}", va="center", ha="left", fontsize=8, color="#334155")
    ax_top.set_yticks(y)
    ax_top.set_yticklabels([str(c).title() for c in top_crops.index], fontsize=8.8)
    ax_top.set_xlabel("Number of records", fontsize=9.8, color="#1E293B")
    ax_top.set_title("Top 12 Crops by Record Count", fontsize=11.5, fontweight="bold", pad=11)
    ax_top.set_xlim(0, top_crops.max() * 1.16)
    ax_top.grid(axis="x", linestyle="--", alpha=0.35, color="#94A3B8")
    ax_top.set_axisbelow(True)

    fig.suptitle(
        f"Stage 2 Historical Yield Dataset EDA (n = {len(valid):,} positive-yield records)",
        fontsize=13,
        fontweight="bold",
        color="#0F172A",
        y=1.01,
    )
    fig.tight_layout()
    out_path = FIGURES_DIR / "eda_yield_distribution.png"
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)

    print(
        f"STAGE2_YIELD: valid_pos={len(valid)} raw_rows={len(df)} "
        f"crops={valid['crop_names'].nunique()} "
        f"median={med:.2f} p95={p95:.2f} p99={p99:.2f}"
    )
    print(f"SAVED: {out_path}")


def main() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    train_df = pd.read_csv(PROCESSED_DIR / "train.csv")
    val_df = pd.read_csv(PROCESSED_DIR / "val.csv")
    test_df = pd.read_csv(PROCESSED_DIR / "test.csv")
    full_df = pd.concat([train_df, val_df, test_df], ignore_index=True)

    plot_crop_distribution(train_df, val_df, test_df)
    plot_feature_correlation_and_distributions(full_df)
    plot_yield_distribution()


if __name__ == "__main__":
    main()
