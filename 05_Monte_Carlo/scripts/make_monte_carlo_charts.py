from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt


# =========================
# File paths
# =========================

def first_existing(*paths):
    for path in paths:
        path = Path(path)
        if path.exists():
            return path
    raise FileNotFoundError("None of these files exist: " + ", ".join(str(Path(p)) for p in paths))

FIXED_CSV = first_existing(
    Path("outputs") / "MC_FIXED_US100_M15_FIXED10" / "03_monte_carlo_paths.csv",
    Path("MC_FIXED_US100_M15_FIXED10") / "03_monte_carlo_paths.csv",
)
DYNAMIC_CSV = first_existing(
    Path("outputs") / "MC_DYNAMIC_US100_M15_DYNAMIC175" / "03_monte_carlo_paths.csv",
    Path("MC_DYNAMIC_US100_M15_DYNAMIC175") / "03_monte_carlo_paths.csv",
)

OUTPUT_DIR = Path("chart_outputs")
OUTPUT_DIR.mkdir(exist_ok=True)


# =========================
# Load data
# =========================

fixed = pd.read_csv(FIXED_CSV)
dynamic = pd.read_csv(DYNAMIC_CSV)

fixed["model"] = "Fixed $10"
dynamic["model"] = "Dynamic 1.75%"

df = pd.concat([fixed, dynamic], ignore_index=True)


# =========================
# Helper function
# =========================

def save_histogram(data, column, title, xlabel, filename, bins=60):
    plt.figure(figsize=(10, 6))

    for model_name, group in data.groupby("model"):
        plt.hist(
            group[column],
            bins=bins,
            alpha=0.5,
            label=model_name
        )

    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel("Number of Monte Carlo Runs")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()

    output_path = OUTPUT_DIR / filename
    plt.savefig(output_path, dpi=300)
    plt.close()

    print(f"Saved: {output_path}")


# =========================
# Figure 4: Final Balance Distribution
# =========================

save_histogram(
    data=df,
    column="final_balance",
    title="Monte Carlo Final Balance Distribution",
    xlabel="Final Balance ($)",
    filename="figure_4_monte_carlo_final_balance_distribution.png"
)


# =========================
# Figure 5: Maximum Drawdown Distribution
# =========================

save_histogram(
    data=df,
    column="max_drawdown_pct",
    title="Monte Carlo Maximum Drawdown Distribution",
    xlabel="Maximum Drawdown (%)",
    filename="figure_5_monte_carlo_max_drawdown_distribution.png"
)


# =========================
# Optional Figure 6: Maximum Consecutive Losses
# =========================

save_histogram(
    data=df,
    column="max_consecutive_losses",
    title="Monte Carlo Maximum Consecutive Losses Distribution",
    xlabel="Maximum Consecutive Losses",
    filename="figure_6_monte_carlo_max_consecutive_losses_distribution.png",
    bins=30
)


print("\nDone. Check the folder:")
print(OUTPUT_DIR.resolve())