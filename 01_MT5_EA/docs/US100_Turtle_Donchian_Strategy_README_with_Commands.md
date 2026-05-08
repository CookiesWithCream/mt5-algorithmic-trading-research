# US100 H1 Turtle Donchian Trend Strategy Research

This README records the profitable Donchian / Turtle trend-following candidates found during MT5 Strategy Tester validation, including the exact PowerShell commands used and what each command achieved.

> Research note: These are historical backtests only. They are not financial advice and do not guarantee future performance.

---

## 1. Strategy Overview

The strongest strategy family so far is:

```text
Instrument      : US100
Timeframe       : H1
Strategy type   : Turtle / Donchian trend-following
Direction       : Long-only
Entry logic     : Buy when price closes above previous Donchian high
Exit logic      : Exit when price closes below previous Donchian low
Initial stop    : ATR-based stop
Trailing stop   : ATR-based trailing stop
Take profit     : None, let winners run
Risk model      : Fixed risk or dynamic percentage risk
Broker/test env : FBS-Demo, MT5 Build 5833
Initial deposit : $1,000
Leverage        : 1:100
Main test period: 2023.01.01 to 2026.04.27
```

The main full-period test is **about 3 years and almost 4 months**, not exactly 4 full years.

Approximate span:

```text
2023.01.01 → 2026.04.27
≈ 3.32 years
```

---

## 2. Core EA Settings

These settings are shared by the profitable US100 Donchian candidates unless stated otherwise.

```text
Expert                         : XAUUSD_Turtle_Donchian_Trend_EA
Symbol                         : US100
Period                         : H1
Direction mode                 : Long-only
EMA filter                     : false
EMA period                     : 200
ATR period                     : 20
ATR multiplier                 : 1.5
ATR trailing                   : true
Trailing ATR multiplier        : 2.0
Fixed TP                       : false
RR input                       : 4.0, unused because fixed TP is false
Session filter                 : false
MYT offset                     : +5
Max spread / ATR               : 0.20
Max open trades                : 1
Reference risk filter          : true
Reference risk USD             : $10
Max stop points                : 0, disabled
Min stop points                : 0, disabled
Initial deposit                : $1,000
Leverage                       : 1:100
```

---

## 3. Strategy Logic

### Entry

```text
Long entry:
- Look back over the previous Donchian entry period.
- If the previous H1 candle closes above the previous Donchian high, open a buy.
- Short entries are disabled.
```

### Exit

```text
Exit:
- Exit the long trade when price closes below the previous Donchian exit low.
- Also use ATR trailing stop to protect profits.
```

### Risk

```text
Fixed risk:
- Risk a fixed USD amount per trade, e.g. $10 or $20.

Dynamic risk:
- Risk a percentage of current equity, e.g. 1%, 2%, or 2.5%.
```

---

## 4. Summary of Profitable Candidates

| Model | Risk | Net Profit | Return on $1,000 | PF | Equity DD | Trades | Win Rate | Recovery | Result |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| US100 H1 Turtle 30/15 | Fixed $10 | +$528.48 | +52.85% | 1.42 | 9.22% | 313 | 37.06% | 3.80 | Best fixed-risk net |
| US100 H1 Turtle 40/15 | Fixed $10 | +$508.90 | +50.89% | 1.44 | 8.15% | 292 | 37.33% | 4.27 | Safer fixed-risk model |
| US100 H1 Turtle 30/10 | Fixed $10 | +$514.26 | +51.43% | 1.41 | 9.12% | 321 | 36.45% | 3.76 | Earlier baseline |
| US100 H1 Turtle 40/10 | Fixed $10 | +$496.55 | +49.66% | 1.42 | 8.04% | 300 | 36.67% | 4.25 | Very safe variant |
| US100 H1 Turtle 30/15 | Fixed $20 | +$1,269.11 | +126.91% | 1.45 | 13.59% | 313 | 37.06% | 4.17 | Best fixed $20 profit |
| US100 H1 Turtle 40/15 | Fixed $20 | +$1,250.60 | +125.06% | 1.48 | 11.99% | 292 | 37.33% | 4.83 | Best fixed $20 safety |
| US100 H1 Turtle 40/15 | Dynamic 1% | +$650.40 | +65.04% | 1.41 | 11.83% | 292 | 37.33% | 3.34 | Conservative dynamic |
| US100 H1 Turtle 40/15 | Dynamic 2% | +$2,136.88 | +213.69% | 1.37 | 26.00% | 292 | 37.33% | 2.62 | Balanced aggressive |
| US100 H1 Turtle 40/15 | Dynamic 2.5% | +$3,231.68 | +323.17% | 1.36 | 30.99% | 292 | 37.33% | 2.50 | Highest safer-model return |
| US100 H1 Turtle 30/15 | Dynamic 2% | +$2,235.54 | +223.55% | 1.33 | 27.93% | 313 | 37.06% | 2.31 | Higher dynamic profit |
| US100 H1 Turtle 30/15 | Dynamic 2.5% | +$3,170.10 | +317.01% | 1.31 | 35.23% | 313 | 37.06% | 2.00 | Highest 30/15 dynamic stress |
| XAUUSD H1 Turtle 30/10 | Fixed $10 | +$426.71 | +42.67% | 1.49 | 15.77% | 220 | 36.82% | 2.30 | Gold version, profitable but weaker DD |

---

# 5. Commands and What They Achieved

## 5.1 US100 H1 Turtle 30/10 Fixed $10 — Earlier Baseline

### Command

```powershell
python build_run_turtle_donchian_trend_ea.py `
  --terminal "C:\Program Files\FBS MetaTrader 5\terminal64.exe" `
  --data-folder "C:\Users\Wong Zhen Hao\AppData\Roaming\MetaQuotes\Terminal\YOUR_TERMINAL_HASH" `
  --symbol US100 `
  --timeframe H1 `
  --from-date 2023.01.01 `
  --to-date 2026.04.27 `
  --deposit 1000 `
  --currency USD `
  --leverage 100 `
  --model 0 `
  --entry-donchian 30 `
  --exit-donchian 10 `
  --direction-mode 1 `
  --atr-period 20 `
  --atr-mult 1.5 `
  --use-atr-trailing `
  --trailing-atr-mult 2.0 `
  --risk-mode 0 `
  --risk-usd 10 `
  --reference-risk-usd 10 `
  --max-spread-to-atr 0.20 `
  --magic 5084131 `
  --deviation-points 30 `
  --run-name us100_h1_turtle30_exit10_longonly_2023_2026_fixed10
```

### What it achieved

```text
Net profit              : +$514.26
Return on $1,000        : +51.43%
Profit factor           : 1.41
Equity DD maximal       : 9.12%
Trades                  : 321
Win rate                : 36.45%
Max consecutive losses  : 9
Recovery factor         : 3.76
```

This was the first major US100 result showing that long-only Turtle/Donchian trend-following worked better than XAUUSD for this strategy family.

---

## 5.2 US100 H1 Turtle 40/10 Fixed $10 — Safer Early Variant

### Command

```powershell
python build_run_turtle_donchian_trend_ea.py `
  --terminal "C:\Program Files\FBS MetaTrader 5\terminal64.exe" `
  --data-folder "C:\Users\Wong Zhen Hao\AppData\Roaming\MetaQuotes\Terminal\YOUR_TERMINAL_HASH" `
  --symbol US100 `
  --timeframe H1 `
  --from-date 2023.01.01 `
  --to-date 2026.04.27 `
  --deposit 1000 `
  --currency USD `
  --leverage 100 `
  --model 0 `
  --entry-donchian 40 `
  --exit-donchian 10 `
  --direction-mode 1 `
  --atr-period 20 `
  --atr-mult 1.5 `
  --use-atr-trailing `
  --trailing-atr-mult 2.0 `
  --risk-mode 0 `
  --risk-usd 10 `
  --reference-risk-usd 10 `
  --max-spread-to-atr 0.20 `
  --magic 5084410 `
  --deviation-points 30 `
  --run-name us100_h1_turtle40_exit10_longonly_2023_2026_fixed10
```

### What it achieved

```text
Net profit              : +$496.55
Return on $1,000        : +49.66%
Profit factor           : 1.42
Equity DD maximal       : 8.04%
Trades                  : 300
Win rate                : 36.67%
Max consecutive losses  : 8
Recovery factor         : 4.25
```

This had slightly lower profit than 30/10, but better drawdown and recovery.

---

## 5.3 US100 H1 Turtle 30/15 Fixed $10 — Best Fixed-Risk Net Profit

### Command

```powershell
python build_run_turtle_donchian_trend_ea.py `
  --terminal "C:\Program Files\FBS MetaTrader 5\terminal64.exe" `
  --data-folder "C:\Users\Wong Zhen Hao\AppData\Roaming\MetaQuotes\Terminal\YOUR_TERMINAL_HASH" `
  --symbol US100 `
  --timeframe H1 `
  --from-date 2023.01.01 `
  --to-date 2026.04.27 `
  --deposit 1000 `
  --currency USD `
  --leverage 100 `
  --model 0 `
  --entry-donchian 30 `
  --exit-donchian 15 `
  --direction-mode 1 `
  --atr-period 20 `
  --atr-mult 1.5 `
  --use-atr-trailing `
  --trailing-atr-mult 2.0 `
  --risk-mode 0 `
  --risk-usd 10 `
  --reference-risk-usd 10 `
  --max-spread-to-atr 0.20 `
  --magic 5084315 `
  --deviation-points 30 `
  --run-name us100_h1_turtle30_exit15_longonly_2023_2026_fixed10
```

### What it achieved

```text
Net profit              : +$528.48
Return on $1,000        : +52.85%
Profit factor           : 1.42
Expected payoff         : +$1.69
Equity DD maximal       : 9.22%
Balance DD maximal      : 8.58%
Trades                  : 313
Win rate                : 37.06%
Max consecutive losses  : 9
Largest win             : +$92.40
Largest loss            : -$10.08
Recovery factor         : 3.80
```

This became the best fixed-risk net profit candidate.

---

## 5.4 US100 H1 Turtle 40/15 Fixed $10 — Safer Fixed-Risk Candidate

### Command

```powershell
python build_run_turtle_donchian_trend_ea.py `
  --terminal "C:\Program Files\FBS MetaTrader 5\terminal64.exe" `
  --data-folder "C:\Users\Wong Zhen Hao\AppData\Roaming\MetaQuotes\Terminal\YOUR_TERMINAL_HASH" `
  --symbol US100 `
  --timeframe H1 `
  --from-date 2023.01.01 `
  --to-date 2026.04.27 `
  --deposit 1000 `
  --currency USD `
  --leverage 100 `
  --model 0 `
  --entry-donchian 40 `
  --exit-donchian 15 `
  --direction-mode 1 `
  --atr-period 20 `
  --atr-mult 1.5 `
  --use-atr-trailing `
  --trailing-atr-mult 2.0 `
  --risk-mode 0 `
  --risk-usd 10 `
  --reference-risk-usd 10 `
  --max-spread-to-atr 0.20 `
  --magic 5084415 `
  --deviation-points 30 `
  --run-name us100_h1_turtle40_exit15_longonly_2023_2026_fixed10
```

### What it achieved

```text
Net profit              : +$508.90
Return on $1,000        : +50.89%
Profit factor           : 1.44
Expected payoff         : +$1.74
Equity DD maximal       : 8.15%
Balance DD maximal      : 7.49%
Trades                  : 292
Win rate                : 37.33%
Max consecutive losses  : 8
Largest win             : +$92.40
Largest loss            : -$10.08
Recovery factor         : 4.27
```

This became the safer fixed-risk candidate because it gave similar profit to 30/15 with lower drawdown and better recovery.

---

## 5.5 US100 H1 Turtle 30/15 Fixed $20 — Best Fixed $20 Profit

### Command

```powershell
python build_run_turtle_donchian_trend_ea.py `
  --terminal "C:\Program Files\FBS MetaTrader 5\terminal64.exe" `
  --data-folder "C:\Users\Wong Zhen Hao\AppData\Roaming\MetaQuotes\Terminal\YOUR_TERMINAL_HASH" `
  --symbol US100 `
  --timeframe H1 `
  --from-date 2023.01.01 `
  --to-date 2026.04.27 `
  --deposit 1000 `
  --currency USD `
  --leverage 100 `
  --model 0 `
  --entry-donchian 30 `
  --exit-donchian 15 `
  --direction-mode 1 `
  --atr-period 20 `
  --atr-mult 1.5 `
  --use-atr-trailing `
  --trailing-atr-mult 2.0 `
  --risk-mode 0 `
  --risk-usd 20 `
  --reference-risk-usd 10 `
  --max-spread-to-atr 0.20 `
  --magic 5084316 `
  --deviation-points 30 `
  --run-name us100_h1_turtle30_exit15_longonly_2023_2026_fixed20
```

### What it achieved

```text
Net profit              : +$1,269.11
Return on $1,000        : +126.91%
Profit factor           : 1.45
Expected payoff         : +$4.05
Equity DD maximal       : 13.59%
Balance DD maximal      : 12.77%
Trades                  : 313
Win rate                : 37.06%
Max consecutive losses  : 9
Largest win             : +$184.82
Largest loss            : -$20.19
Recovery factor         : 4.17
```

This showed fixed-risk scaling worked well.

---

## 5.6 US100 H1 Turtle 40/15 Fixed $20 — Best Fixed $20 Safety

### Command

```powershell
python build_run_turtle_donchian_trend_ea.py `
  --terminal "C:\Program Files\FBS MetaTrader 5\terminal64.exe" `
  --data-folder "C:\Users\Wong Zhen Hao\AppData\Roaming\MetaQuotes\Terminal\YOUR_TERMINAL_HASH" `
  --symbol US100 `
  --timeframe H1 `
  --from-date 2023.01.01 `
  --to-date 2026.04.27 `
  --deposit 1000 `
  --currency USD `
  --leverage 100 `
  --model 0 `
  --entry-donchian 40 `
  --exit-donchian 15 `
  --direction-mode 1 `
  --atr-period 20 `
  --atr-mult 1.5 `
  --use-atr-trailing `
  --trailing-atr-mult 2.0 `
  --risk-mode 0 `
  --risk-usd 20 `
  --reference-risk-usd 10 `
  --max-spread-to-atr 0.20 `
  --magic 5084416 `
  --deviation-points 30 `
  --run-name us100_h1_turtle40_exit15_longonly_2023_2026_fixed20
```

### What it achieved

```text
Net profit              : +$1,250.60
Return on $1,000        : +125.06%
Profit factor           : 1.48
Expected payoff         : +$4.28
Equity DD maximal       : 11.99%
Balance DD maximal      : 11.13%
Trades                  : 292
Win rate                : 37.33%
Max consecutive losses  : 8
Largest win             : +$184.82
Largest loss            : -$20.19
Recovery factor         : 4.83
```

This became the strongest fixed-risk safety model.

---

## 5.7 US100 H1 Turtle 40/15 Dynamic 1%

### Command

```powershell
python build_run_turtle_donchian_trend_ea.py `
  --terminal "C:\Program Files\FBS MetaTrader 5\terminal64.exe" `
  --data-folder "C:\Users\Wong Zhen Hao\AppData\Roaming\MetaQuotes\Terminal\YOUR_TERMINAL_HASH" `
  --symbol US100 `
  --timeframe H1 `
  --from-date 2023.01.01 `
  --to-date 2026.04.27 `
  --deposit 1000 `
  --currency USD `
  --leverage 100 `
  --model 0 `
  --entry-donchian 40 `
  --exit-donchian 15 `
  --direction-mode 1 `
  --atr-period 20 `
  --atr-mult 1.5 `
  --use-atr-trailing `
  --trailing-atr-mult 2.0 `
  --risk-mode 1 `
  --risk-percent 1 `
  --reference-risk-usd 10 `
  --max-spread-to-atr 0.20 `
  --magic 5084417 `
  --deviation-points 30 `
  --run-name us100_h1_turtle40_exit15_longonly_2023_2026_dyn1
```

### What it achieved

```text
Net profit              : +$650.40
Return on $1,000        : +65.04%
Profit factor           : 1.41
Equity DD maximal       : 11.83%
Trades                  : 292
Win rate                : 37.33%
Max consecutive losses  : 8
Recovery factor         : 3.34
```

This was conservative but underperformed fixed $20 because dynamic 1% starts around $10 risk and only grows gradually.

---

## 5.8 US100 H1 Turtle 40/15 Dynamic 2% — Balanced Aggressive Candidate

### Command

```powershell
python build_run_turtle_donchian_trend_ea.py `
  --terminal "C:\Program Files\FBS MetaTrader 5\terminal64.exe" `
  --data-folder "C:\Users\Wong Zhen Hao\AppData\Roaming\MetaQuotes\Terminal\YOUR_TERMINAL_HASH" `
  --symbol US100 `
  --timeframe H1 `
  --from-date 2023.01.01 `
  --to-date 2026.04.27 `
  --deposit 1000 `
  --currency USD `
  --leverage 100 `
  --model 0 `
  --entry-donchian 40 `
  --exit-donchian 15 `
  --direction-mode 1 `
  --atr-period 20 `
  --atr-mult 1.5 `
  --use-atr-trailing `
  --trailing-atr-mult 2.0 `
  --risk-mode 1 `
  --risk-percent 2 `
  --reference-risk-usd 10 `
  --max-spread-to-atr 0.20 `
  --magic 5084420 `
  --deviation-points 30 `
  --run-name us100_h1_turtle40_exit15_longonly_2023_2026_dyn2
```

### What it achieved

```text
Net profit              : +$2,136.88
Return on $1,000        : +213.69%
Approx simple yearly    : ~64% per year over ~3.32 years
Profit factor           : 1.37
Expected payoff         : +$7.32
Equity DD maximal       : 26.00%
Balance DD maximal      : 24.47%
Trades                  : 292
Win rate                : 37.33%
Max consecutive losses  : 8
Largest win             : +$462.00
Largest loss            : -$61.57
Recovery factor         : 2.62
```

This is currently the best balanced aggressive model.

---

## 5.9 US100 H1 Turtle 40/15 Dynamic 2.5% — Highest Return Safer-Structure Model

### Command

```powershell
python build_run_turtle_donchian_trend_ea.py `
  --terminal "C:\Program Files\FBS MetaTrader 5\terminal64.exe" `
  --data-folder "C:\Users\Wong Zhen Hao\AppData\Roaming\MetaQuotes\Terminal\YOUR_TERMINAL_HASH" `
  --symbol US100 `
  --timeframe H1 `
  --from-date 2023.01.01 `
  --to-date 2026.04.27 `
  --deposit 1000 `
  --currency USD `
  --leverage 100 `
  --model 0 `
  --entry-donchian 40 `
  --exit-donchian 15 `
  --direction-mode 1 `
  --atr-period 20 `
  --atr-mult 1.5 `
  --use-atr-trailing `
  --trailing-atr-mult 2.0 `
  --risk-mode 1 `
  --risk-percent 2.5 `
  --reference-risk-usd 10 `
  --max-spread-to-atr 0.20 `
  --magic 5084425 `
  --deviation-points 30 `
  --run-name us100_h1_turtle40_exit15_longonly_2023_2026_dyn25
```

### What it achieved

```text
Net profit              : +$3,231.68
Return on $1,000        : +323.17%
Approx simple yearly    : ~97% per year over ~3.32 years
Profit factor           : 1.36
Expected payoff         : +$11.07
Equity DD maximal       : 30.99%
Balance DD maximal      : 29.26%
Trades                  : 292
Win rate                : 37.33%
Max consecutive losses  : 8
Largest win             : +$817.22
Largest loss            : -$105.54
Recovery factor         : 2.50
```

This gave the highest return among the safer 40/15 structure, but with heavier drawdown.

---

## 5.10 US100 H1 Turtle 30/15 Dynamic 2%

### Command

```powershell
python build_run_turtle_donchian_trend_ea.py `
  --terminal "C:\Program Files\FBS MetaTrader 5\terminal64.exe" `
  --data-folder "C:\Users\Wong Zhen Hao\AppData\Roaming\MetaQuotes\Terminal\YOUR_TERMINAL_HASH" `
  --symbol US100 `
  --timeframe H1 `
  --from-date 2023.01.01 `
  --to-date 2026.04.27 `
  --deposit 1000 `
  --currency USD `
  --leverage 100 `
  --model 0 `
  --entry-donchian 30 `
  --exit-donchian 15 `
  --direction-mode 1 `
  --atr-period 20 `
  --atr-mult 1.5 `
  --use-atr-trailing `
  --trailing-atr-mult 2.0 `
  --risk-mode 1 `
  --risk-percent 2 `
  --reference-risk-usd 10 `
  --max-spread-to-atr 0.20 `
  --magic 5084320 `
  --deviation-points 30 `
  --run-name us100_h1_turtle30_exit15_longonly_2023_2026_dyn2
```

### What it achieved

```text
Net profit              : +$2,235.54
Return on $1,000        : +223.55%
Profit factor           : 1.33
Expected payoff         : +$7.14
Equity DD maximal       : 27.93%
Balance DD maximal      : 26.47%
Trades                  : 313
Win rate                : 37.06%
Max consecutive losses  : 9
Largest win             : +$520.54
Largest loss            : -$66.30
Recovery factor         : 2.31
```

This produced slightly higher profit than 40/15 dynamic 2%, but with higher drawdown and worse PF.

---

## 5.11 US100 H1 Turtle 30/15 Dynamic 2.5%

### Command

```powershell
python build_run_turtle_donchian_trend_ea.py `
  --terminal "C:\Program Files\FBS MetaTrader 5\terminal64.exe" `
  --data-folder "C:\Users\Wong Zhen Hao\AppData\Roaming\MetaQuotes\Terminal\YOUR_TERMINAL_HASH" `
  --symbol US100 `
  --timeframe H1 `
  --from-date 2023.01.01 `
  --to-date 2026.04.27 `
  --deposit 1000 `
  --currency USD `
  --leverage 100 `
  --model 0 `
  --entry-donchian 30 `
  --exit-donchian 15 `
  --direction-mode 1 `
  --atr-period 20 `
  --atr-mult 1.5 `
  --use-atr-trailing `
  --trailing-atr-mult 2.0 `
  --risk-mode 1 `
  --risk-percent 2.5 `
  --reference-risk-usd 10 `
  --max-spread-to-atr 0.20 `
  --magic 5084325 `
  --deviation-points 30 `
  --run-name us100_h1_turtle30_exit15_longonly_2023_2026_dyn25
```

### What it achieved

```text
Net profit              : +$3,170.10
Return on $1,000        : +317.01%
Profit factor           : 1.31
Expected payoff         : +$10.13
Equity DD maximal       : 35.23%
Balance DD maximal      : 33.62%
Trades                  : 313
Win rate                : 37.06%
Max consecutive losses  : 9
Largest win             : +$817.22
Largest loss            : -$107.74
Recovery factor         : 2.00
```

This had high return, but the drawdown was heavier than 40/15 dynamic 2.5%.

---

## 6. Year-by-Year Validation: US100 30/10 Fixed $10

This was the earlier US100 baseline that passed yearly validation.

| Year | Net Profit | PF | Trades | Win Rate | Equity DD | Notes |
|---|---:|---:|---:|---:|---:|---|
| 2023 | +$249.96 | 1.57 | 117 | 34.19% | 7.21% | Strong |
| 2024 | +$217.94 | 1.54 | 107 | 39.25% | 7.56% | Strong |
| 2025 | +$10.24 | 1.03 | 79 | 37.97% | 13.27% | Weak but positive |
| 2026 Jan-Apr | +$36.12 | 1.38 | 18 | 27.78% | 5.01% | Positive so far |

The year-by-year validation showed that 2025 was weak, but the strategy still stayed positive instead of collapsing.

---

## 7. Current Ranking

### Best Forward-Demo Safety Candidate

```text
US100 H1 Turtle 40/15
Risk: fixed $20 or dynamic 1%
Reason:
- Similar profit to 30/15
- Better PF
- Lower DD
- Better recovery factor
```

### Best Balanced Aggressive Candidate

```text
US100 H1 Turtle 40/15
Risk: dynamic 2%
Reason:
- +$2,136.88 net profit
- 26.00% equity DD
- Max consecutive losses: 8
- Strong return/DD balance
```

### Highest Return, Higher Stress Candidate

```text
US100 H1 Turtle 40/15
Risk: dynamic 2.5%
Reason:
- +$3,231.68 net profit
- 30.99% equity DD
- Highest return among safer 40/15 models
```

### Best Fixed-Risk Profit Candidate

```text
US100 H1 Turtle 30/15
Risk: fixed $20
Reason:
- +$1,269.11 net profit
- 13.59% equity DD
- Strong fixed-risk scaling
```

---

## 8. Interpretation

The Donchian / Turtle trend-following family performed much better than the earlier RSI, EMA cross, MACD, range-breakout, and lower-timeframe scalping tests.

The key pattern discovered:

```text
US100 long-only trend-following works better than XAUUSD and XAGUSD for this strategy.
Short-side trades were avoided entirely.
Higher-timeframe H1 breakout logic was more robust than M3/M5 scalping logic.
The 40/15 model is slightly safer than 30/15.
The 30/15 model has slightly higher fixed-risk profit.
```

The best current research direction is to continue from the **US100 H1 Turtle 40/15 and 30/15 models**, then validate with:

```text
1. Additional year-by-year tests for 40/15 and 30/15 dynamic models
2. Forward demo testing
3. Other brokers or different US100 historical data
4. Robustness tests with nearby parameters
5. Monte Carlo / randomized trade sequence stress tests
```

---

## 9. Suggested Next Commands

### 9.1 Year-by-Year Test for 40/15 Fixed $20

Use this format and change dates/run-name/magic for each year.

```powershell
python build_run_turtle_donchian_trend_ea.py `
  --terminal "C:\Program Files\FBS MetaTrader 5\terminal64.exe" `
  --data-folder "C:\Users\Wong Zhen Hao\AppData\Roaming\MetaQuotes\Terminal\YOUR_TERMINAL_HASH" `
  --symbol US100 `
  --timeframe H1 `
  --from-date 2023.01.01 `
  --to-date 2023.12.31 `
  --deposit 1000 `
  --currency USD `
  --leverage 100 `
  --model 0 `
  --entry-donchian 40 `
  --exit-donchian 15 `
  --direction-mode 1 `
  --atr-period 20 `
  --atr-mult 1.5 `
  --use-atr-trailing `
  --trailing-atr-mult 2.0 `
  --risk-mode 0 `
  --risk-usd 20 `
  --reference-risk-usd 10 `
  --max-spread-to-atr 0.20 `
  --magic 5084423 `
  --deviation-points 30 `
  --run-name us100_h1_turtle40_exit15_longonly_2023_fixed20
```

### 9.2 Forward Demo Candidate Command: 40/15 Dynamic 2%

```powershell
python build_run_turtle_donchian_trend_ea.py `
  --terminal "C:\Program Files\FBS MetaTrader 5\terminal64.exe" `
  --data-folder "C:\Users\Wong Zhen Hao\AppData\Roaming\MetaQuotes\Terminal\YOUR_TERMINAL_HASH" `
  --symbol US100 `
  --timeframe H1 `
  --from-date 2023.01.01 `
  --to-date 2026.04.27 `
  --deposit 1000 `
  --currency USD `
  --leverage 100 `
  --model 0 `
  --entry-donchian 40 `
  --exit-donchian 15 `
  --direction-mode 1 `
  --atr-period 20 `
  --atr-mult 1.5 `
  --use-atr-trailing `
  --trailing-atr-mult 2.0 `
  --risk-mode 1 `
  --risk-percent 2 `
  --reference-risk-usd 10 `
  --max-spread-to-atr 0.20 `
  --magic 5084420 `
  --deviation-points 30 `
  --run-name us100_h1_turtle40_exit15_longonly_2023_2026_dyn2
```

---

## 10. Caution

These are backtest results only. They are not financial advice and do not guarantee future performance.

Before any live usage:

```text
- Run forward demo testing
- Validate on another broker/data source
- Check slippage and spread behavior
- Confirm contract size and lot sizing
- Monitor drawdown tolerance
- Avoid over-optimizing parameters
```