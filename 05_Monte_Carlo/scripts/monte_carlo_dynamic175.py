"""
Clean Monte Carlo simulator for MT5 Strategy Tester .xlsx reports.

Place this script in the same folder as the original MT5 exported .xlsx report.
Then run it with the report filename.

The script:
1. Reads the MT5 .xlsx report directly.
2. Extracts completed closing deals where Direction == "out".
3. Calculates net trade result as Profit + Swap + Commission.
4. Runs Monte Carlo simulations.
5. Creates a clean output folder automatically.

Requirements:
    python -m pip install pandas numpy openpyxl
"""

import argparse
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd


# ============================================================
# Settings
# ============================================================
INITIAL_BALANCE_DEFAULT = 1000.0
RUNS_DEFAULT = 10000


# ============================================================
# Utility functions
# ============================================================
def clean_col_name(x):
    if pd.isna(x):
        return ""
    return str(x).strip().lower().replace("\n", " ")


def to_number(x):
    if pd.isna(x):
        return 0.0

    if isinstance(x, (int, float, np.integer, np.floating)):
        return float(x)

    s = str(x).strip()
    s = s.replace(" ", "").replace(",", "")
    s = re.sub(r"[^0-9\.\-\+]", "", s)

    if s in ["", "-", "+", ".", "-.", "+."]:
        return 0.0

    try:
        return float(s)
    except ValueError:
        return 0.0


def max_drawdown(equity_curve):
    equity = np.asarray(equity_curve, dtype=float)
    peak = np.maximum.accumulate(equity)
    dd_money = peak - equity

    with np.errstate(divide="ignore", invalid="ignore"):
        dd_pct = np.where(peak > 0, dd_money / peak * 100.0, 0.0)

    return float(dd_money.max()), float(dd_pct.max())


def longest_losing_streak(values):
    max_streak = 0
    current = 0

    for x in values:
        if x < 0:
            current += 1
            max_streak = max(max_streak, current)
        else:
            current = 0

    return max_streak


# ============================================================
# MT5 extraction
# ============================================================
def find_deals_table(raw_df):
    useful = {"time", "deal", "type", "direction", "volume", "price", "commission", "swap", "profit", "balance"}

    for idx in range(len(raw_df)):
        row = [clean_col_name(x) for x in raw_df.iloc[idx].tolist()]
        row_set = set(row)

        if "direction" in row_set and "profit" in row_set and len(row_set.intersection(useful)) >= 5:
            data = raw_df.iloc[idx + 1:].copy()
            data.columns = raw_df.iloc[idx].tolist()
            return data

    raise ValueError("Could not find MT5 Deals table. Export the full Strategy Tester report as .xlsx.")


def extract_closed_trades(report_path):
    report_path = Path(report_path)

    if not report_path.exists():
        raise FileNotFoundError(f"Report file not found: {report_path}")

    sheets = pd.read_excel(report_path, sheet_name=None, header=None, engine="openpyxl")

    for sheet_name, raw in sheets.items():
        try:
            deals = find_deals_table(raw)
        except Exception:
            continue

        col_map = {clean_col_name(c): c for c in deals.columns}

        if "direction" not in col_map or "profit" not in col_map:
            continue

        direction_col = col_map["direction"]
        profit_col = col_map["profit"]
        swap_col = col_map.get("swap")
        commission_col = col_map.get("commission")
        balance_col = col_map.get("balance")

        direction = deals[direction_col].astype(str).str.strip().str.lower()
        closed = deals[direction == "out"].copy()

        if len(closed) == 0:
            continue

        closed["profit_numeric"] = closed[profit_col].apply(to_number)
        closed["swap_numeric"] = closed[swap_col].apply(to_number) if swap_col else 0.0
        closed["commission_numeric"] = closed[commission_col].apply(to_number) if commission_col else 0.0
        closed["net_pl"] = closed["profit_numeric"] + closed["swap_numeric"] + closed["commission_numeric"]

        if balance_col:
            closed["balance_numeric"] = closed[balance_col].apply(to_number)
        else:
            raise ValueError("Balance column not found. Dynamic model requires Balance after each closed trade.")

        closed = closed[closed["net_pl"].notna()].copy()
        closed = closed.reset_index(drop=True)

        if len(closed) > 0:
            return closed, sheet_name

    raise ValueError("Could not extract completed closed trades from report.")


# ============================================================
# Dynamic return conversion
# ============================================================
def calculate_dynamic_returns(closed, initial_balance):
    """
    For dynamic percent-risk models, Monte Carlo should use return per trade.

    MT5 Balance column is balance AFTER the closed trade.
    Therefore:
        balance_before[0] = initial_balance
        balance_before[n] = previous row's balance_after
        return[n] = net_pl[n] / balance_before[n]
    """
    balance_after = closed["balance_numeric"].astype(float).to_numpy()
    pl = closed["net_pl"].astype(float).to_numpy()

    balance_before = np.insert(balance_after[:-1], 0, initial_balance)
    trade_return = pl / balance_before

    result = closed.copy()
    result["balance_before"] = balance_before
    result["trade_return"] = trade_return
    result["trade_return_pct"] = trade_return * 100.0

    return result, trade_return, balance_after


# ============================================================
# Backtest summary
# ============================================================
def summarize_dynamic_backtest(trade_returns, balance_after, initial_balance):
    returns = np.asarray(trade_returns, dtype=float)
    wins = returns[returns > 0]
    losses = returns[returns < 0]

    equity_curve = np.insert(np.asarray(balance_after, dtype=float), 0, initial_balance)
    dd_money, dd_pct = max_drawdown(equity_curve)

    return {
        "trades": int(len(returns)),
        "wins": int(len(wins)),
        "losses": int(len(losses)),
        "win_rate_pct": float(len(wins) / len(returns) * 100.0) if len(returns) else 0.0,
        "final_balance": float(equity_curve[-1]),
        "net_profit": float(equity_curve[-1] - initial_balance),
        "max_drawdown_money": dd_money,
        "max_drawdown_pct": dd_pct,
        "max_consecutive_losses": int(longest_losing_streak(returns)),
        "average_trade_return_pct": float(np.mean(returns) * 100.0) if len(returns) else 0.0,
        "median_trade_return_pct": float(np.median(returns) * 100.0) if len(returns) else 0.0,
        "largest_win_return_pct": float(np.max(returns) * 100.0) if len(returns) else 0.0,
        "largest_loss_return_pct": float(np.min(returns) * 100.0) if len(returns) else 0.0,
    }


# ============================================================
# Monte Carlo for dynamic returns
# ============================================================
def simulate_dynamic_returns(returns, runs, initial_balance, method, seed):
    rng = np.random.default_rng(seed)
    returns = np.asarray(returns, dtype=float)
    n = len(returns)
    rows = []

    for run in range(runs):
        if method == "shuffle_without_replacement":
            sample = rng.permutation(returns)

        elif method == "bootstrap_with_replacement":
            sample = rng.choice(returns, size=n, replace=True)

        elif method == "stress_missed_trades_and_worse_losses":
            sample = rng.choice(returns, size=n, replace=True).copy()

            missed = rng.random(n) < 0.05
            sample[missed] = 0.0

            worse = (sample < 0) & (rng.random(n) < 0.05)
            sample[worse] *= 1.25

        else:
            raise ValueError(method)

        equity = [initial_balance]
        balance = initial_balance

        for r in sample:
            balance = balance * (1.0 + r)
            equity.append(balance)

        equity = np.asarray(equity, dtype=float)
        dd_money, dd_pct = max_drawdown(equity)

        rows.append({
            "run": run + 1,
            "method": method,
            "final_balance": float(equity[-1]),
            "net_profit": float(equity[-1] - initial_balance),
            "max_drawdown_money": dd_money,
            "max_drawdown_pct": dd_pct,
            "min_balance": float(equity.min()),
            "max_balance": float(equity.max()),
            "max_consecutive_losses": int(longest_losing_streak(sample)),
        })

    return pd.DataFrame(rows)


def summarize_mc(paths, initial_balance):
    rows = []

    for method, g in paths.groupby("method"):
        rows.append({
            "method": method,
            "runs": len(g),
            "final_balance_median": g["final_balance"].median(),
            "final_balance_p05": g["final_balance"].quantile(0.05),
            "final_balance_p95": g["final_balance"].quantile(0.95),
            "net_profit_median": g["net_profit"].median(),
            "net_profit_p05": g["net_profit"].quantile(0.05),
            "net_profit_p95": g["net_profit"].quantile(0.95),
            "max_dd_pct_median": g["max_drawdown_pct"].median(),
            "max_dd_pct_p95": g["max_drawdown_pct"].quantile(0.95),
            "max_dd_pct_max": g["max_drawdown_pct"].max(),
            "prob_final_loss_pct": (g["final_balance"] < initial_balance).mean() * 100.0,
            "prob_dd_over_20_pct": (g["max_drawdown_pct"] > 20).mean() * 100.0,
            "prob_dd_over_30_pct": (g["max_drawdown_pct"] > 30).mean() * 100.0,
            "prob_dd_over_40_pct": (g["max_drawdown_pct"] > 40).mean() * 100.0,
            "max_consecutive_losses_p95": g["max_consecutive_losses"].quantile(0.95),
            "max_consecutive_losses_max": g["max_consecutive_losses"].max(),
        })

    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description="Monte Carlo simulation for dynamic percent-risk MT5 model.")
    parser.add_argument("--report", required=True, help="MT5 dynamic-risk .xlsx report")
    parser.add_argument("--runs", type=int, default=RUNS_DEFAULT)
    parser.add_argument("--initial-balance", type=float, default=INITIAL_BALANCE_DEFAULT)
    parser.add_argument("--name", default="US100_M15_DYNAMIC175", help="Output folder label")
    parser.add_argument("--output-root", default="outputs", help="Folder where Monte Carlo output folders are created")

    args = parser.parse_args()

    report_path = Path(args.report)
    outdir = Path(args.output_root) / f"MC_DYNAMIC_{args.name}"
    outdir.mkdir(parents=True, exist_ok=True)

    closed, sheet_name = extract_closed_trades(report_path)
    extracted, trade_returns, balance_after = calculate_dynamic_returns(closed, args.initial_balance)

    backtest_summary = summarize_dynamic_backtest(trade_returns, balance_after, args.initial_balance)

    methods = [
        "shuffle_without_replacement",
        "bootstrap_with_replacement",
        "stress_missed_trades_and_worse_losses",
    ]

    paths = pd.concat(
        [simulate_dynamic_returns(trade_returns, args.runs, args.initial_balance, method, seed=200 + i)
         for i, method in enumerate(methods)],
        ignore_index=True,
    )

    mc_summary = summarize_mc(paths, args.initial_balance)

    extracted.to_csv(outdir / "01_extracted_closed_trades_with_returns.csv", index=False)
    pd.DataFrame([backtest_summary]).to_csv(outdir / "02_backtest_summary.csv", index=False)
    paths.to_csv(outdir / "03_monte_carlo_paths.csv", index=False)
    mc_summary.to_csv(outdir / "04_monte_carlo_summary.csv", index=False)

    print("\n================ DYNAMIC BACKTEST SUMMARY ================")
    for k, v in backtest_summary.items():
        print(f"{k}: {v}")

    print("\n================ DYNAMIC MONTE CARLO SUMMARY ================")
    print(mc_summary.to_string(index=False))

    print("\nOutput folder created:")
    print(outdir.resolve())


if __name__ == "__main__":
    main()
