# Smoke Test Results

Validated in the packaged folder structure:

```powershell
cd "Research Model Package\05_Monte_Carlo"
python scripts\monte_carlo_fixed10.py --report "..\02_MT5_Reports\ReportTester-R2.xlsx" --runs 100 --initial-balance 1000 --name US100_M15_FIXED10
python scripts\monte_carlo_dynamic175.py --report "..\02_MT5_Reports\ReportTester-R1.xlsx" --runs 100 --initial-balance 1000 --name US100_M15_DYNAMIC175
python scripts\make_monte_carlo_charts.py
```

Results:

- Fixed-risk Monte Carlo script runs successfully and extracts 621 closed trades.
- Dynamic-risk Monte Carlo script runs successfully and extracts 621 closed trades.
- Chart script runs successfully and creates the Monte Carlo chart PNG files in `05_Monte_Carlo/chart_outputs/`.
- EA builder script argument parser works with `--help`. Full MT5 Strategy Tester execution requires MetaTrader 5 on Windows and cannot be executed in this Linux sandbox.

Note:

- The Python Monte Carlo scripts calculate closed-trade balance curves from completed deals.
- The paper reports MT5 maximum equity drawdown from the Strategy Tester reports, which can differ slightly from closed-trade balance drawdown because MT5 equity drawdown includes floating intra-trade movement.
