# US100 M15 Turtle Donchian EA Manual Testing README

This README documents the standalone EA created for manual MT5 Strategy Tester validation of the chosen Donchian strategy.

> Strategy chosen: **US100 M15 Turtle 160/60 Dynamic 2%**

---

## 1. Purpose

The goal of this EA is to manually reproduce the Python build-run backtest result inside MT5 Strategy Tester.

The chosen benchmark result is:

```text
Symbol        : US100
Timeframe     : M15
Period        : 2023.01.01 to 2026.04.27
Risk          : Dynamic 2%
Net Profit    : +$10,053.83
PF            : 1.29
Equity DD     : 35.56%
Trades        : 621
Win Rate      : 35.59%
```

The manual EA was created by extracting the same embedded `EA_CODE` from the Python builder script and setting the default inputs to the researched M15 dynamic 2% setup.

---

## 2. EA File

Recommended file name:

```text
DONCHIAN NEW US100.mq5
```

or:

```text
US100_Turtle_Donchian_Trend_EA_EXACT_FROM_BUILDER.mq5
```

Recommended MT5 folder:

```text
C:\Users\Wong Zhen Hao\AppData\Roaming\MetaQuotes\Terminal\YOU_TERMINAL_HASH\MQL5\Experts\Research\
```

After compiling in MetaEditor, select the EX5 in Strategy Tester, for example:

```text
Expert: DONCHIAN NEW US100.ex5
```

---

## 3. Strategy Logic

```text
Entry:
BUY only when the previous closed M15 candle closes above the previous 160-candle Donchian high.

Initial SL:
Entry price - ATR(80) × 1.5

TP:
No fixed take profit.

Trailing:
ATR(80) × 2.0 trailing stop.

Exit:
Close BUY when the previous closed M15 candle closes below the previous 60-candle Donchian low,
or when ATR trailing stop is hit.

Risk:
2% of current equity per trade.

Direction:
Long-only.
```

---

## 4. Required Strategy Tester Settings

Use these settings for reproducing the benchmark.

```text
Expert      : DONCHIAN NEW US100.ex5
Symbol      : US100
Timeframe   : M15
Date        : Custom period
From        : 2023.01.01
To          : 2026.04.27
Forward     : No
Deposit     : 1000
Currency    : USD
Leverage    : 1:100
Optimization: Disabled
Visual mode : Off
```

### Modelling setting

For exact research reproduction:

```text
Modelling: Every tick
Delay    : Zero latency, ideal execution
```

For realism validation:

```text
Modelling: Every tick based on real ticks
Delay    : 164 ms latency, or broker/server latency available in tester
```

Both tests matched closely in the manual MT5 test.

---

## 5. Required EA Inputs

Set or verify these in the **Inputs** tab.

```text
InpEntryDonchianPeriod      = 160
InpExitDonchianPeriod       = 60
InpDirectionMode            = 1
InpUseEMAFilter             = false
InpEMAPeriod                = 200

InpATRPeriod                = 80
InpATRMultiplier            = 1.5
InpUseATRTrailing           = true
InpTrailingATRMultiplier    = 2.0

InpUseFixedTP               = false
InpRR                       = 4.0

InpRiskMode                 = 1
InpRiskUSD                  = 10.0
InpRiskPercent              = 2.0

InpUseSessionFilter         = false
InpMYTOffsetHours           = 5
InpSessionStartHHMM         = 0
InpSessionEndHHMM           = 2359

InpMaxSpreadToATR           = 0.20
InpMaxOpenTrades            = 1

InpMagic                    = 50815662
InpDeviationPoints          = 30

InpUseReferenceRiskFilter   = true
InpReferenceRiskUSD         = 10.0
InpMaxStopPoints            = 0.0
InpMinStopPoints            = 0.0

InpPrintDebug               = false
InpPrintSummary             = true
```

---

## 6. Benchmark Manual Backtest Result

### Test 1: Every tick, zero latency

```text
History Quality             : 99%
Bars                        : 77059
Ticks                       : 192270761
Initial Deposit             : $1,000
Total Net Profit            : +$10,053.83
Gross Profit                : +$44,499.55
Gross Loss                  : -$34,445.72
Balance DD Maximal          : $3,666.56 / 33.06%
Equity DD Maximal           : $4,060.30 / 35.56%
Profit Factor               : 1.29
Expected Payoff             : +$16.19
Recovery Factor             : 2.48
Sharpe Ratio                : 4.98
Total Trades                : 621
Long Trades                 : 621 / 35.59%
Short Trades                : 0
Profit Trades               : 221 / 35.59%
Loss Trades                 : 400 / 64.41%
Largest Profit Trade        : +$1,502.04
Largest Loss Trade          : -$220.53
Average Profit Trade        : +$201.36
Average Loss Trade          : -$86.11
Max Consecutive Wins        : 5
Max Consecutive Losses      : 13
```

### Test 2: Every tick based on real ticks, 164 ms latency

```text
History Quality             : 0% shown by MT5
Bars                        : 77059
Ticks                       : 192270761
Initial Deposit             : $1,000
Total Net Profit            : +$10,076.12
Gross Profit                : +$44,680.86
Gross Loss                  : -$34,604.74
Balance DD Maximal          : $3,686.09 / 33.10%
Equity DD Maximal           : $4,079.83 / 35.59%
Profit Factor               : 1.29
Expected Payoff             : +$16.23
Recovery Factor             : 2.47
Sharpe Ratio                : 19.32
Total Trades                : 621
Long Trades                 : 621 / 35.59%
Short Trades                : 0
Profit Trades               : 221 / 35.59%
Loss Trades                 : 400 / 64.41%
Largest Profit Trade        : +$1,502.04
Largest Loss Trade          : -$222.50
Average Profit Trade        : +$202.18
Average Loss Trade          : -$86.51
Max Consecutive Wins        : 5
Max Consecutive Losses      : 13
```

### Interpretation

```text
The real-tick + latency validation was almost identical to the every-tick zero-latency benchmark.

This confirms that the standalone EA now matches the Python build-run EA logic closely.
```

---

## 7. Why the First Manual EA Result Was Different

A manually recreated EA previously produced around +$6.3k instead of +$10k.

Reason:

```text
The manually recreated EA logic was close but not identical to the Python builder EA_CODE.
Small differences in Donchian indexing, entry/exit order, trailing update timing, or lot sizing can change many trades.
```

Fix:

```text
Use the EA extracted directly from the uploaded Python builder's EA_CODE.
```

After using the exact builder-based EA, the result matched:

```text
Expected benchmark: +$10,053.83
Manual MT5 result : +$10,053.83
```

---

## 8. Where MT5 Backtest Results Show

After running Strategy Tester, results appear at the bottom panel.

Useful tabs:

```text
Backtest : summary report
Graph    : balance/equity curve
Results  : every trade
Journal  : EA logs and errors
Inputs   : parameters used
Report   : full tester report
```

To save report:

```text
Right click inside Backtest tab → Report / Save as Report
```

To find saved reports from Python build-run tests:

```powershell
Get-ChildItem "C:\Users\Wong Zhen Hao\AppData\Roaming\MetaQuotes\Terminal\YOUR_TERMINAL_HASH" -Filter "*.htm" |
  Sort-Object LastWriteTime -Descending |
  Select-Object -First 10 Name, LastWriteTime, FullName
```

---

## 9. Full EA Code

```cpp
//+------------------------------------------------------------------+
//| US100_Turtle_Donchian_Trend_EA_EXACT_FROM_BUILDER.mq5           |
//| Extracted from uploaded Python build-run script EA_CODE.         |
//| Default inputs set to US100 M15 160/60 dynamic 2%.               |
//| Keep Expert name/path flexible; compile under any file name.      |
//+------------------------------------------------------------------+
#property strict
#property version "1.00"
#include <Trade/Trade.mqh>
CTrade trade;

input int      InpEntryDonchianPeriod=160;
input int      InpExitDonchianPeriod=60;
input int      InpDirectionMode=1;          // 0 both, 1 long only, 2 short only          // 0 both, 1 long only, 2 short only
input bool     InpUseEMAFilter=false;
input int      InpEMAPeriod=200;
input int      InpATRPeriod=80;
input double   InpATRMultiplier=1.5;
input bool     InpUseATRTrailing=true;
input double   InpTrailingATRMultiplier=2.0;
input bool     InpUseFixedTP=false;
input double   InpRR=4.0;
input int      InpRiskMode=1;              // 0 fixed USD, 1 equity percent              // 0 fixed USD, 1 equity percent
input double   InpRiskUSD=10.0;
input double   InpRiskPercent=2.0;
input bool     InpUseSessionFilter=false;
input int      InpMYTOffsetHours=5;
input int      InpSessionStartHHMM=0;
input int      InpSessionEndHHMM=2359;
input double   InpMaxSpreadToATR=0.20;
input int      InpMaxOpenTrades=1;
input long     InpMagic=50815662;
input int      InpDeviationPoints=30;
input bool     InpUseReferenceRiskFilter=true;
input double   InpReferenceRiskUSD=10.0;
input double   InpMaxStopPoints=0.0;
input double   InpMinStopPoints=0.0;
input bool     InpPrintDebug=false;
input bool     InpPrintSummary=true;

int g_atr=INVALID_HANDLE, g_ema=INVALID_HANDLE;
datetime g_last_bar_time=0;
long g_bars=0,g_breakouts=0,g_exits=0,g_skip_dir=0,g_skip_ema=0,g_skip_spread=0,g_skip_lot=0,g_skip_ref=0,g_skip_maxstop=0,g_skip_minstop=0,g_skip_open=0,g_orders=0,g_order_fail=0,g_exit_ok=0,g_exit_fail=0,g_trails=0,g_indfail=0;

int HHMM(datetime t){ datetime myt=t+InpMYTOffsetHours*3600; MqlDateTime d; TimeToStruct(myt,d); return d.hour*100+d.min; }
bool IsSession(datetime t){ if(!InpUseSessionFilter) return true; int h=HHMM(t); if(InpSessionStartHHMM<=InpSessionEndHHMM) return h>=InpSessionStartHHMM && h<=InpSessionEndHHMM; return h>=InpSessionStartHHMM || h<=InpSessionEndHHMM; }
bool DirectionAllowed(int dir){ if(InpDirectionMode==0) return true; if(InpDirectionMode==1 && dir<0) return false; if(InpDirectionMode==2 && dir>0) return false; return true; }
bool Copy1(int h,int buf,double &v){ double a[1]; if(CopyBuffer(h,buf,1,1,a)!=1){g_indfail++;return false;} v=a[0]; return true; }
bool GetATR(double &atr){ return Copy1(g_atr,0,atr)&&atr>0; }

bool Channel(int period,int start,double &upper,double &lower){ upper=-DBL_MAX; lower=DBL_MAX; for(int s=start;s<start+period;s++){ double h=iHigh(_Symbol,PERIOD_CURRENT,s), l=iLow(_Symbol,PERIOD_CURRENT,s); if(h<=0||l<=0) return false; if(h>upper) upper=h; if(l<lower) lower=l; } return upper>lower && lower<DBL_MAX; }
int EntrySignal(){ double u,l; if(!Channel(InpEntryDonchianPeriod,2,u,l)) return 0; double c=iClose(_Symbol,PERIOD_CURRENT,1); if(c>u) return 1; if(c<l) return -1; return 0; }
int ExitSignal(int pos_type){ double u,l; if(!Channel(InpExitDonchianPeriod,2,u,l)) return 0; double c=iClose(_Symbol,PERIOD_CURRENT,1); if(pos_type==POSITION_TYPE_BUY && c<l) return -1; if(pos_type==POSITION_TYPE_SELL && c>u) return 1; return 0; }

int CountOwn(){ int n=0; for(int i=PositionsTotal()-1;i>=0;i--){ ulong t=PositionGetTicket(i); if(t==0) continue; if(!PositionSelectByTicket(t)) continue; if(PositionGetString(POSITION_SYMBOL)==_Symbol && PositionGetInteger(POSITION_MAGIC)==InpMagic) n++; } return n; }
bool GetOwn(ulong &ticket,int &type,double &sl,double &tp){ for(int i=PositionsTotal()-1;i>=0;i--){ ulong t=PositionGetTicket(i); if(t==0) continue; if(!PositionSelectByTicket(t)) continue; if(PositionGetString(POSITION_SYMBOL)==_Symbol && PositionGetInteger(POSITION_MAGIC)==InpMagic){ ticket=t; type=(int)PositionGetInteger(POSITION_TYPE); sl=PositionGetDouble(POSITION_SL); tp=PositionGetDouble(POSITION_TP); return true; }} return false; }

double NormVol(double v){ double mn=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MIN), mx=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_MAX), st=SymbolInfoDouble(_Symbol,SYMBOL_VOLUME_STEP); if(st<=0) st=0.01; if(v<mn) return 0; if(v>mx) v=mx; double out=MathFloor(v/st)*st; if(out<mn) return 0; return NormalizeDouble(out,2); }
double RiskAmt(){ if(InpRiskMode==1) return AccountInfoDouble(ACCOUNT_EQUITY)*InpRiskPercent/100.0; return InpRiskUSD; }
double LotByRisk(double stop,double risk){ if(stop<=0||risk<=0) return 0; double ts=SymbolInfoDouble(_Symbol,SYMBOL_TRADE_TICK_SIZE), tv=SymbolInfoDouble(_Symbol,SYMBOL_TRADE_TICK_VALUE); if(ts<=0||tv<=0) return 0; double loss=(stop/ts)*tv; if(loss<=0) return 0; return NormVol(risk/loss); }

bool PassEMA(int dir){ if(!InpUseEMAFilter) return true; double ema; if(!Copy1(g_ema,0,ema)) return false; double c=iClose(_Symbol,PERIOD_CURRENT,1); if(dir>0 && c<=ema) return false; if(dir<0 && c>=ema) return false; return true; }
bool CheckEntry(int dir,double atr,double stop){ if(!DirectionAllowed(dir)){g_skip_dir++; return false;} if(!PassEMA(dir)){g_skip_ema++; return false;} if(InpMaxOpenTrades>=0 && CountOwn()>=InpMaxOpenTrades){g_skip_open++; return false;} double spread=SymbolInfoDouble(_Symbol,SYMBOL_ASK)-SymbolInfoDouble(_Symbol,SYMBOL_BID); if(InpMaxSpreadToATR>0 && atr>0 && spread/atr>InpMaxSpreadToATR){g_skip_spread++; return false;} double pts=stop/_Point; if(InpMaxStopPoints>0 && pts>InpMaxStopPoints){g_skip_maxstop++; return false;} if(InpMinStopPoints>0 && pts<InpMinStopPoints){g_skip_minstop++; return false;} if(InpUseReferenceRiskFilter && LotByRisk(stop,InpReferenceRiskUSD)<=0){g_skip_ref++; return false;} if(LotByRisk(stop,RiskAmt())<=0){g_skip_lot++; return false;} return true; }

void Manage(){ ulong tk; int type; double sl,tp; if(!GetOwn(tk,type,sl,tp)) return; int ex=ExitSignal(type); if(ex!=0){g_exits++; if(trade.PositionClose(tk)) g_exit_ok++; else g_exit_fail++; return;} if(!InpUseATRTrailing) return; double atr; if(!GetATR(atr)) return; double bid=SymbolInfoDouble(_Symbol,SYMBOL_BID), ask=SymbolInfoDouble(_Symbol,SYMBOL_ASK); if(type==POSITION_TYPE_BUY){ double nsl=NormalizeDouble(bid-atr*InpTrailingATRMultiplier,_Digits); if(sl<=0 || nsl>sl){ if(trade.PositionModify(tk,nsl,tp)) g_trails++; }} else { double nsl=NormalizeDouble(ask+atr*InpTrailingATRMultiplier,_Digits); if(sl<=0 || nsl<sl){ if(trade.PositionModify(tk,nsl,tp)) g_trails++; }} }

bool OpenTrade(int dir){ double atr; if(!GetATR(atr)) return false; double stop=atr*InpATRMultiplier; if(!CheckEntry(dir,atr,stop)) return false; double lot=LotByRisk(stop,RiskAmt()); if(lot<=0){g_skip_lot++; return false;} trade.SetExpertMagicNumber(InpMagic); trade.SetDeviationInPoints(InpDeviationPoints); trade.SetTypeFillingBySymbol(_Symbol); bool ok=false; if(dir>0){ double e=SymbolInfoDouble(_Symbol,SYMBOL_ASK), sl=NormalizeDouble(e-stop,_Digits), tp=0; if(InpUseFixedTP) tp=NormalizeDouble(e+stop*InpRR,_Digits); ok=trade.Buy(lot,_Symbol,0,sl,tp,"Turtle BUY"); } else { double e=SymbolInfoDouble(_Symbol,SYMBOL_BID), sl=NormalizeDouble(e+stop,_Digits), tp=0; if(InpUseFixedTP) tp=NormalizeDouble(e-stop*InpRR,_Digits); ok=trade.Sell(lot,_Symbol,0,sl,tp,"Turtle SELL"); } if(ok) g_orders++; else g_order_fail++; return ok; }

void TryTrade(){ g_bars++; datetime st=iTime(_Symbol,PERIOD_CURRENT,1); if(st<=0) return; Manage(); if(!IsSession(st)) return; if(CountOwn()>0) return; int dir=EntrySignal(); if(dir==0) return; g_breakouts++; OpenTrade(dir); }
void Summary(){ if(!InpPrintSummary) return; Print("========== TURTLE_SUMMARY =========="); Print("symbol=",_Symbol); Print("period=",EnumToString((ENUM_TIMEFRAMES)_Period)); Print("entry_donchian=",InpEntryDonchianPeriod); Print("exit_donchian=",InpExitDonchianPeriod); Print("atr_mult=",DoubleToString(InpATRMultiplier,2)); Print("trail=",InpUseATRTrailing," trail_mult=",DoubleToString(InpTrailingATRMultiplier,2)); Print("orders=",g_orders," fails=",g_order_fail," breakouts=",g_breakouts," exits=",g_exits," trails=",g_trails); Print("skips dir/ema/spread/open/lot/ref/max/min=",g_skip_dir,"/",g_skip_ema,"/",g_skip_spread,"/",g_skip_open,"/",g_skip_lot,"/",g_skip_ref,"/",g_skip_maxstop,"/",g_skip_minstop); Print("indicator_fail=",g_indfail); Print("========== END_TURTLE_SUMMARY =========="); }
int OnInit(){ g_atr=iATR(_Symbol,PERIOD_CURRENT,InpATRPeriod); g_ema=iMA(_Symbol,PERIOD_CURRENT,InpEMAPeriod,0,MODE_EMA,PRICE_CLOSE); if(g_atr==INVALID_HANDLE||g_ema==INVALID_HANDLE){Print("indicator handle failed ",GetLastError()); return INIT_FAILED;} return INIT_SUCCEEDED; }
void OnDeinit(const int reason){ Summary(); if(g_atr!=INVALID_HANDLE) IndicatorRelease(g_atr); if(g_ema!=INVALID_HANDLE) IndicatorRelease(g_ema); }
double OnTester(){ Summary(); return TesterStatistics(STAT_PROFIT); }
void OnTick(){ datetime t=iTime(_Symbol,PERIOD_CURRENT,0); if(t<=0||t==g_last_bar_time) return; g_last_bar_time=t; TryTrade(); }

```

---

## 10. Next Manual Tests

Recommended next validations:

```text
1. Forward demo on US100 M15.
2. Test another broker's US100/NAS100 equivalent.
3. Try worse delay/slippage scenarios.
4. Test 2023, 2024, 2025, 2026 separately using the same manual EA.
5. Keep long-only as benchmark.
6. Optional experiment: DirectionMode 2 sell-only for bearish years.
7. Optional experiment: DirectionMode 0 both directions, but compare carefully.
```

Recommended live/demo risk caution:

```text
Dynamic 2% is aggressive.
Dynamic 1% may be more realistic for first forward demo.
Fixed $10 is the cleanest conservative benchmark.
```
