# Donchian / Turtle Strategy Discovery Log

This README documents the Donchian / Turtle strategy discovery process from the early pair/instrument tests to the profitable US100 H1 models, then the stronger US100 M15 time-equivalent discovery.

> Disclaimer: These are historical MT5 backtest results only. They are for research and education, not financial advice. Past performance does not guarantee future results.

---

## 1. Core Strategy Family

The successful strategy family is a **Donchian / Turtle trend-following breakout EA**.

```text
Core idea:
Buy strength, let winners run, cut failed trends.

Entry:
Long when the previous closed candle closes above the previous Donchian entry high.

Exit:
Close long when the previous closed candle closes below the previous Donchian exit low.

Stop Loss:
ATR-based initial stop.

Trailing:
ATR-based trailing stop.

Take Profit:
No fixed TP.

Direction:
The profitable versions are long-only.

Risk:
Fixed USD risk or dynamic percentage risk.

Max open trades:
1
```

The strategy did **not** perform well when applied blindly to every pair/timeframe. The strongest discovery is that **US100 long-only trend following** works much better than the earlier XAUUSD/XAGUSD/US500 attempts.

---

## 2. Main Test Environment

```text
Broker/Test Environment : FBS-Demo
MT5 Build               : 5833
Initial Deposit          : $1,000
Currency                 : USD
Leverage                 : 1:100
Main test period          : 2023.01.01 to 2026.04.27
Approx test length        : ~3.32 years
Modelling                 : Every tick
Spread filter             : Max Spread / ATR = 0.20
Max open trades           : 1
```

---

## 3. Early Pair / Instrument Discovery

### 3.1 XAUUSD H1 Turtle 30/10 Fixed $10

```text
Symbol              : XAUUSD
Timeframe           : H1
Entry Donchian      : 30
Exit Donchian       : 10
ATR period          : 20
ATR multiplier      : 1.5
Trailing ATR        : 2.0
Direction           : Long-only
Risk                : Fixed $10
```

| Metric | Value |
|---|---:|
| Net Profit | +$426.71 |
| Profit Factor | 1.49 |
| Trades | 220 |
| Win Rate | 36.82% |
| Winning / Losing Trades | 81 / 139 |
| Equity DD | 15.77% |
| Balance DD | 14.41% |
| Recovery Factor | 2.30 |
| Max Consecutive Losses | 15 |
| Largest Win | +$150.88 |
| Largest Loss | -$11.32 |

**Interpretation:** XAUUSD was profitable, but drawdown was higher and the strategy was less attractive than US100.

---

### 3.2 XAGUSD H1 Turtle 30/10 Fixed $10

| Metric | Value |
|---|---:|
| Net Profit | -$177.12 |
| Profit Factor | 0.54 |
| Trades | 62 |
| Win Rate | 25.81% |
| Winning / Losing Trades | 16 / 46 |
| Equity DD | 19.07% |

**Verdict:** Rejected.

---

### 3.3 US500 H1 Turtle 30/10 Fixed $10

| Metric | Value |
|---|---:|
| Net Profit | -$4.20 |
| Profit Factor | 1.00 |
| Trades | 336 |
| Win Rate | 33.04% |
| Winning / Losing Trades | 111 / 225 |
| Equity DD | 27.08% |

**Verdict:** Nearly breakeven but poor drawdown. Rejected compared to US100.

---

## 4. US100 H1 Discovery

US100 became the strongest instrument because long-only trend-following fitted the index behavior much better.

### 4.1 US100 H1 Turtle 30/10 Fixed $10

```text
Symbol              : US100
Timeframe           : H1
Entry Donchian      : 30
Exit Donchian       : 10
ATR period          : 20
ATR multiplier      : 1.5
Trailing ATR        : 2.0
Direction           : Long-only
Risk                : Fixed $10
```

| Metric | Value |
|---|---:|
| Net Profit | +$514.26 |
| Profit Factor | 1.41 |
| Trades | 321 |
| Win Rate | 36.45% |
| Winning / Losing Trades | 117 / 204 |
| Equity DD | 9.12% |
| Recovery Factor | 3.76 |
| Largest Win | +$92.40 |
| Largest Loss | -$10.08 |

**Interpretation:** First strong US100 result. This proved the strategy family could work.

#### Year-by-year validation, 30/10 fixed $10

| Year | Net Profit | PF | Trades | Win Rate | Wins / Losses | Equity DD | Notes |
|---|---:|---:|---:|---:|---:|---:|---|
| 2023 | +$249.96 | 1.57 | 117 | 34.19% | 40 / 77 | 7.21% | Strong |
| 2024 | +$217.94 | 1.54 | 107 | 39.25% | 42 / 65 | 7.56% | Strong |
| 2025 | +$10.24 | 1.03 | 79 | 37.97% | 30 / 49 | 13.27% | Weak but positive |
| 2026 Jan-Apr | +$36.12 | 1.38 | 18 | 27.78% | 5 / 13 | 5.01% | Positive |

---

### 4.2 US100 H1 Turtle 40/10 Fixed $10

| Metric | Value |
|---|---:|
| Net Profit | +$496.55 |
| Profit Factor | 1.42 |
| Trades | 300 |
| Win Rate | 36.67% |
| Winning / Losing Trades | 110 / 190 |
| Equity DD | 8.04% |
| Balance DD | 7.37% |
| Recovery Factor | 4.25 |
| Max Consecutive Losses | 8 |

**Interpretation:** Slightly lower profit than 30/10, but very controlled drawdown.

---

### 4.3 US100 H1 Turtle 30/15

```text
Symbol              : US100
Timeframe           : H1
Entry Donchian      : 30
Exit Donchian       : 15
ATR period          : 20
ATR multiplier      : 1.5
Trailing ATR        : 2.0
Direction           : Long-only
TP                  : None
```

| Risk Model | Net Profit | Final Balance | PF | Trades | Win Rate | Wins / Losses | Equity DD | Balance DD | Recovery | Max Consecutive Losses | Largest Win | Largest Loss |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fixed $10 | +$528.48 | $1,528.48 | 1.42 | 313 | 37.06% | 116 / 197 | 9.22% | 8.58% | 3.80 | 9 | +$92.40 | -$10.08 |
| Fixed $20 | +$1,269.11 | $2,269.11 | 1.45 | 313 | 37.06% | 116 / 197 | 13.59% | 12.77% | 4.17 | 9 | +$184.82 | -$20.19 |
| Dynamic 2% | +$2,235.54 | $3,235.54 | 1.33 | 313 | 37.06% | 116 / 197 | 27.93% | 26.47% | 2.31 | 9 | +$520.54 | -$66.30 |
| Dynamic 2.5% | +$3,170.10 | $4,170.10 | 1.31 | 313 | 37.06% | 116 / 197 | 35.23% | 33.62% | 2.00 | 9 | +$817.22 | -$107.74 |

**Interpretation:** 30/15 had slightly higher fixed-risk net profit, but the 40/15 version was cleaner and safer.

---

### 4.4 US100 H1 Turtle 40/15

This became the first flagship strategy before the M15 discovery.

```text
Symbol              : US100
Timeframe           : H1
Entry Donchian      : 40
Exit Donchian       : 15
ATR period          : 20
ATR multiplier      : 1.5
Trailing ATR        : 2.0
Direction           : Long-only
TP                  : None
```

| Risk Model | Net Profit | Final Balance | PF | Trades | Win Rate | Wins / Losses | Equity DD | Balance DD | Recovery | Max Consecutive Losses | Largest Win | Largest Loss |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fixed $10 | +$508.90 | $1,508.90 | 1.44 | 292 | 37.33% | 109 / 183 | 8.15% | 7.49% | 4.27 | 8 | +$92.40 | -$10.08 |
| Fixed $20 | +$1,250.60 | $2,250.60 | 1.48 | 292 | 37.33% | 109 / 183 | 11.99% | 11.13% | 4.83 | 8 | +$184.82 | -$20.19 |
| Dynamic 1% | +$650.40 | $1,650.40 | 1.41 | 292 | 37.33% | 109 / 183 | 11.83% | 10.99% | 3.34 | 8 | +$114.09 | -$15.45 |
| Dynamic 2% | +$2,136.88 | $3,136.88 | 1.37 | 292 | 37.33% | 109 / 183 | 26.00% | 24.47% | 2.62 | 8 | +$462.00 | -$61.57 |
| Dynamic 2.5% | +$3,231.68 | $4,231.68 | 1.36 | 292 | 37.33% | 109 / 183 | 30.99% | 29.26% | 2.50 | 8 | +$817.22 | -$105.54 |

**Interpretation:** This was the stable H1 flagship. It had strong longevity, reliable trend-following behavior, and survived multiple years.

#### H1 40/15 Dynamic 2.5% year-by-year

Each year was tested with a fresh $1,000 account.

| Year | Net Profit | PF | Trades | Win Rate | Wins / Losses | Equity DD | Max Consecutive Losses | Largest Win | Largest Loss |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2023 | +$880.58 | 1.37 | 105 | 35.24% | 37 / 68 | 24.68% | 8 | +$399.30 | -$52.73 |
| 2024 | +$1,019.10 | 1.79 | 98 | 40.82% | 40 / 58 | 18.95% | 7 | +$347.02 | -$35.89 |
| 2025 | -$53.42 | 0.93 | 74 | 36.49% | 27 / 47 | 29.09% | 8 | +$184.82 | -$24.86 |
| 2026 Jan-Apr | +$108.70 | 1.57 | 15 | 33.33% | 5 / 10 | 8.02% | 4 | +$181.61 | -$26.39 |

**Interpretation:** 2025 was the weak year, likely because US100 had bearish/choppy conditions and the EA was long-only. However, even standalone 2025 did not come close to blowing the account.

---

## 5. Raw Lower Timeframe Tests

The first lower timeframe test used the same 40/15 settings directly on M30 and M15. This increased trade count but added too much noise.

### 5.1 US100 M30 40/15 Fixed $10

| Metric | Value |
|---|---:|
| Net Profit | +$207.40 |
| Profit Factor | 1.08 |
| Trades | 644 |
| Win Rate | 33.85% |
| Wins / Losses | 218 / 426 |
| Equity DD | 16.58% |
| Recovery Factor | 1.01 |

**Verdict:** Weak.

### 5.2 US100 M15 40/15 Fixed $10

| Metric | Value |
|---|---:|
| Net Profit | +$587.20 |
| Profit Factor | 1.11 |
| Trades | 1190 |
| Win Rate | 31.93% |
| Wins / Losses | 380 / 810 |
| Equity DD | 18.29% |
| Recovery Factor | 1.77 |

**Verdict:** Profitable but noisy. Needed time-equivalent scaling.

---

## 6. Time-Equivalent Lower Timeframe Discovery

The major discovery was to convert the H1 time-window into equivalent lower-timeframe candles.

```text
H1 40/15 means:
Entry window = 40 hours
Exit window  = 15 hours
ATR20        = about 20 hours of volatility

M15 equivalent:
Entry Donchian = 40 × 4 = 160
Exit Donchian  = 15 × 4 = 60
ATR period     = 20 × 4 = 80

M30 equivalent:
Entry Donchian = 40 × 2 = 80
Exit Donchian  = 15 × 2 = 30
ATR period     = 20 × 2 = 40
```

---

### 6.1 US100 M30 Turtle 80/30 Fixed $10

```text
Symbol              : US100
Timeframe           : M30
Entry Donchian      : 80
Exit Donchian       : 30
ATR period          : 40
ATR multiplier      : 1.5
Trailing ATR        : 2.0
Direction           : Long-only
Risk                : Fixed $10
```

| Metric | Value |
|---|---:|
| Net Profit | +$623.76 |
| Profit Factor | 1.31 |
| Expected Payoff | +$1.36 |
| Trades | 459 |
| Win Rate | 33.55% |
| Wins / Losses | 154 / 305 |
| Equity DD | 9.21% |
| Balance DD | 8.59% |
| Recovery Factor | 4.13 |
| Sharpe Ratio | 3.39 |
| Max Consecutive Losses | 11 |
| Largest Win | +$103.55 |
| Largest Loss | -$10.03 |

**Interpretation:** Good, but weaker than M15 160/60.

---

### 6.2 US100 M15 Turtle 160/60 Fixed $10

```text
Symbol              : US100
Timeframe           : M15
Entry Donchian      : 160
Exit Donchian       : 60
ATR period          : 80
ATR multiplier      : 1.5
Trailing ATR        : 2.0
Direction           : Long-only
Risk                : Fixed $10
TP                  : None
```

| Metric | Value |
|---|---:|
| Net Profit | +$1,278.57 |
| Final Balance | $2,278.57 |
| Profit Factor | 1.46 |
| Expected Payoff | +$2.06 |
| Trades | 621 |
| Win Rate | 35.59% |
| Wins / Losses | 221 / 400 |
| Equity DD | 8.20% |
| Balance DD | 7.39% |
| Recovery Factor | 6.93 |
| Sharpe Ratio | 5.93 |
| Max Consecutive Losses | 13 |
| Largest Win | +$99.67 |
| Largest Loss | -$10.29 |

**Interpretation:** This became the best fixed-risk quality model. It had higher profit than H1 while keeping drawdown around the same level.

---

## 7. US100 M15 160/60 Dynamic Risk Results

This is the main strategy family now.

```text
Symbol              : US100
Timeframe           : M15
Entry Donchian      : 160
Exit Donchian       : 60
ATR period          : 80
ATR multiplier      : 1.5
Trailing ATR        : 2.0
Direction           : Long-only
TP                  : None
```

| Risk Model | Net Profit | Final Balance | PF | Trades | Win Rate | Wins / Losses | Equity DD | Balance DD | Recovery | Max Consecutive Losses | Largest Win | Largest Loss |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fixed $10 | +$1,278.57 | $2,278.57 | 1.46 | 621 | 35.59% | 221 / 400 | 8.20% | 7.39% | 6.93 | 13 | +$99.67 | -$10.29 |
| Dynamic 1% | +$2,590.14 | $3,590.14 | 1.37 | 621 | 35.59% | 221 / 400 | 18.02% | 16.59% | 4.03 | 13 | +$281.64 | -$33.97 |
| **Dynamic 2%** | **+$10,053.83** | **$11,053.83** | **1.29** | **621** | **35.59%** | **221 / 400** | **35.56%** | **33.06%** | **2.48** | **13** | **+$1,502.04** | **-$220.53** |
| Dynamic 2.5% | +$17,297.95 | $18,297.95 | 1.27 | 621 | 35.59% | 221 / 400 | 42.47% | 39.68% | 2.11 | 13 | +$2,863.27 | -$464.68 |

---

## 8. Chosen Best Balance: US100 M15 160/60 Dynamic 2%

This is the currently chosen **best balanced high-return strategy**.

```text
Chosen Strategy:
US100 M15 Turtle 160/60 Dynamic 2%

Reason:
- Highest practical return with survivable drawdown
- +$10,053.83 from $1,000 over ~3.32 years
- 35.56% equity DD
- 621 trades
- All year-by-year standalone tests stayed positive
- Real-tick + latency validation stayed almost identical
```

### Full-period result

| Metric | Value |
|---|---:|
| Net Profit | +$10,053.83 |
| Final Balance | $11,053.83 |
| Return on $1,000 | +1005.38% |
| Profit Factor | 1.29 |
| Expected Payoff | +$16.19 |
| Trades | 621 |
| Win Rate | 35.59% |
| Winning / Losing Trades | 221 / 400 |
| Equity DD | 35.56% |
| Balance DD | 33.06% |
| Recovery Factor | 2.48 |
| Sharpe Ratio | 4.98 |
| Largest Win | +$1,502.04 |
| Largest Loss | -$220.53 |
| Max Consecutive Wins | 5 |
| Max Consecutive Losses | 13 |

---

## 9. US100 M15 160/60 Dynamic 2% Year-by-Year

Each year was tested with a fresh $1,000 account.

| Year | Net Profit | Return | PF | Trades | Win Rate | Wins / Losses | Equity DD | Balance DD | Max Consecutive Losses | Largest Win | Largest Loss | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 2023 | +$1,955.88 | +195.59% | 1.52 | 185 | 36.76% | 68 / 117 | 23.80% | 21.29% | 13 | +$528.16 | -$64.85 | Very strong |
| 2024 | +$1,258.85 | +125.89% | 1.40 | 190 | 34.74% | 66 / 124 | 26.39% | 24.15% | 10 | +$274.10 | -$41.27 | Strong |
| 2025 | +$292.05 | +29.21% | 1.15 | 186 | 37.10% | 69 / 117 | 31.36% | 28.87% | 8 | +$125.25 | -$29.89 | Weak but positive |
| 2026 Jan-Apr | +$147.76 | +14.78% | 1.31 | 60 | 30.00% | 18 / 42 | 19.54% | 17.84% | 7 | +$140.82 | -$22.64 | Positive so far |

**Key discovery:** Unlike the H1 2.5% model, the M15 dynamic 2% model stayed positive in every standalone year, including weak 2025.

---

## 10. Real-Tick / Latency Validation

After converting the EA into a standalone MQ5/EX5 for manual testing, the chosen M15 dynamic 2% model reproduced the benchmark.

### Every tick, zero latency

| Metric | Value |
|---|---:|
| Net Profit | +$10,053.83 |
| PF | 1.29 |
| Equity DD | 35.56% |
| Trades | 621 |
| Win Rate | 35.59% |

### Every tick based on real ticks, 164 ms latency

| Metric | Value |
|---|---:|
| Net Profit | +$10,076.12 |
| PF | 1.29 |
| Equity DD | 35.59% |
| Trades | 621 |
| Win Rate | 35.59% |
| Largest Win | +$1,502.04 |
| Largest Loss | -$222.50 |

**Interpretation:** The real-tick latency test was almost identical to the every-tick zero-latency result. This suggests the strategy is not overly fragile to tick modelling or small execution delay in MT5 Strategy Tester.

---

## 11. Final Ranking

### Best Chosen Balanced High-Return Strategy

```text
US100 M15 Turtle 160/60 dynamic 2%
Net: +$10,053.83
PF: 1.29
Equity DD: 35.56%
Trades: 621
Year-by-year: all positive
```

### Best Lower-Risk Dynamic Strategy

```text
US100 M15 Turtle 160/60 dynamic 1%
Net: +$2,590.14
PF: 1.37
Equity DD: 18.02%
Trades: 621
```

### Best Conservative Fixed-Risk Strategy

```text
US100 M15 Turtle 160/60 fixed $10
Net: +$1,278.57
PF: 1.46
Equity DD: 8.20%
Trades: 621
```

### Highest Return, Too Aggressive / Document Only

```text
US100 M15 Turtle 160/60 dynamic 2.5%
Net: +$17,297.95
PF: 1.27
Equity DD: 42.47%
Trades: 621
```

### Best H1 Slower-Timeframe Flagship

```text
US100 H1 Turtle 40/15 dynamic 2%
Net: +$2,136.88
PF: 1.37
Equity DD: 26.00%
Trades: 292
```

---

## 12. Main Lessons

```text
1. US100 was much better than XAUUSD, XAGUSD, and US500 for this strategy.
2. Long-only performed best.
3. Shorting was not part of the profitable results.
4. Raw lower-timeframe 40/15 was too noisy.
5. Time-equivalent scaling was the breakthrough.
6. M15 160/60 outperformed H1 40/15 significantly.
7. Dynamic 2% became the chosen best balance between return and drawdown.
8. Dynamic 2.5% had huge profit but too much drawdown for normal risk appetite.
9. 2025 was weak, but the M15 dynamic 2% strategy still stayed positive.
10. Real-tick + latency validation matched the benchmark closely.
```

---

## 13. Next Steps

```text
1. Forward demo test US100 M15 160/60 dynamic 2%.
2. Save all reports and screenshots.
3. Test another broker's NAS100/US100 symbol.
4. Test worse latency/slippage scenarios.
5. Consider a lower-risk live profile such as dynamic 1% or fixed risk first.
6. Keep dynamic 2% as the main high-return demo candidate.
```
