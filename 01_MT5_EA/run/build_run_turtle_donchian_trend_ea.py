#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, subprocess, time
from datetime import datetime
from pathlib import Path
from typing import Optional

EA_NAME='XAUUSD_Turtle_Donchian_Trend_EA'
MQ5_NAME=EA_NAME+'.mq5'
EX5_NAME=EA_NAME+'.ex5'

EA_CODE=r'''
#property strict
#property version "1.00"
#include <Trade/Trade.mqh>
CTrade trade;

input int      InpEntryDonchianPeriod=55;
input int      InpExitDonchianPeriod=20;
input int      InpDirectionMode=0;          // 0 both, 1 long only, 2 short only
input bool     InpUseEMAFilter=false;
input int      InpEMAPeriod=200;
input int      InpATRPeriod=20;
input double   InpATRMultiplier=2.0;
input bool     InpUseATRTrailing=true;
input double   InpTrailingATRMultiplier=2.5;
input bool     InpUseFixedTP=false;
input double   InpRR=4.0;
input int      InpRiskMode=0;              // 0 fixed USD, 1 equity percent
input double   InpRiskUSD=10.0;
input double   InpRiskPercent=1.0;
input bool     InpUseSessionFilter=false;
input int      InpMYTOffsetHours=5;
input int      InpSessionStartHHMM=0;
input int      InpSessionEndHHMM=2359;
input double   InpMaxSpreadToATR=0.20;
input int      InpMaxOpenTrades=1;
input long     InpMagic=5080001;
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
'''

def norm_date(s):
    s=str(s).strip()
    return s if '.' in s else datetime.strptime(s,'%Y-%m-%d').strftime('%Y.%m.%d')

def norm_tf(tf):
    m={'M1':'M1','1':'M1','M3':'3','3':'3','M5':'M5','5':'M5','M15':'M15','15':'M15','M30':'M30','30':'M30','H1':'H1','60':'H1','H4':'H4','D1':'D1'}
    return m.get(str(tf).upper(),str(tf).upper())

def find_terminal(x: Optional[str]):
    if x:
        p=Path(x)
        if p.exists(): return p
        raise FileNotFoundError(x)
    for c in [r'C:\Program Files\FBS MetaTrader 5\terminal64.exe',r'C:\Program Files\MetaTrader 5\terminal64.exe']:
        p=Path(c)
        if p.exists(): return p
    raise FileNotFoundError('Pass --terminal path')

def dirs(df):
    ex=df/'MQL5'/'Experts'/'Research'; prof=df/'MQL5'/'Profiles'/'Tester'; cfg=df/'tester_configs'
    for d in (ex,prof,cfg): d.mkdir(parents=True,exist_ok=True)
    return ex,prof,cfg

def write_set(path,args):
    txt=f"""InpEntryDonchianPeriod={args.entry_donchian}
InpExitDonchianPeriod={args.exit_donchian}
InpDirectionMode={args.direction_mode}
InpUseEMAFilter={str(args.use_ema_filter).lower()}
InpEMAPeriod={args.ema_period}
InpATRPeriod={args.atr_period}
InpATRMultiplier={args.atr_mult}
InpUseATRTrailing={str(args.use_atr_trailing).lower()}
InpTrailingATRMultiplier={args.trailing_atr_mult}
InpUseFixedTP={str(args.use_fixed_tp).lower()}
InpRR={args.rr}
InpRiskMode={args.risk_mode}
InpRiskUSD={args.risk_usd}
InpRiskPercent={args.risk_percent}
InpUseSessionFilter={str(args.use_session_filter).lower()}
InpMYTOffsetHours={args.myt_offset_hours}
InpSessionStartHHMM={args.session_start}
InpSessionEndHHMM={args.session_end}
InpMaxSpreadToATR={args.max_spread_to_atr}
InpMaxOpenTrades={args.max_open_trades}
InpMagic={args.magic}
InpDeviationPoints={args.deviation_points}
InpUseReferenceRiskFilter={str(args.use_reference_risk_filter).lower()}
InpReferenceRiskUSD={args.reference_risk_usd}
InpMaxStopPoints={args.max_stop_points}
InpMinStopPoints={args.min_stop_points}
InpPrintDebug={str(args.print_debug).lower()}
InpPrintSummary={str(args.print_summary).lower()}
"""
    path.write_text(txt,encoding='utf-16')

def write_ini(path,setfile,args,report,expert,period):
    txt=f"""[Tester]
Expert={expert}
ExpertParameters={setfile.name}
Symbol={args.symbol}
Period={period}
Model={args.model}
FromDate={norm_date(args.from_date)}
ToDate={norm_date(args.to_date)}
ForwardMode=0
Deposit={args.deposit}
Currency={args.currency}
Leverage=1:{args.leverage}
ExecutionMode=0
Optimization=0
Visual={1 if args.visual else 0}
Report={report}
ReplaceReport=1
ShutdownTerminal={0 if args.no_shutdown else 1}
"""
    path.write_text(txt,encoding='utf-16')

def compile_ea(term,src,ex5,timeout):
    me=term.parent/'MetaEditor64.exe'
    if not me.exists(): me=term.parent/'metaeditor64.exe'
    log=src.parent/'compile_turtle.log'
    if ex5.exists(): ex5.unlink()
    if log.exists(): log.unlink()
    cmd=f'"{me}" /compile:"{src}" /log:"{log}"'
    print('='*80); print('COMPILING EA'); print('='*80); print(cmd)
    p=subprocess.run(cmd,shell=True,cwd=str(me.parent),capture_output=True,text=True,timeout=timeout)
    for _ in range(20):
        if ex5.exists() or log.exists(): break
        time.sleep(.5)
    if log.exists():
        lines=log.read_text(errors='ignore').splitlines()
        print('\n'.join(lines[-80:]))
    if not ex5.exists():
        print(p.stdout); print(p.stderr); raise RuntimeError(f'EX5 not found: {ex5}')

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--terminal'); ap.add_argument('--data-folder',required=True)
    ap.add_argument('--symbol',default='XAUUSD'); ap.add_argument('--timeframe',default='H4')
    ap.add_argument('--from-date',default='2023.01.01'); ap.add_argument('--to-date',default='2026.04.27')
    ap.add_argument('--model',type=int,default=0); ap.add_argument('--visual',action='store_true')
    ap.add_argument('--deposit',type=float,default=1000); ap.add_argument('--currency',default='USD'); ap.add_argument('--leverage',type=int,default=100)
    ap.add_argument('--entry-donchian',type=int,default=55); ap.add_argument('--exit-donchian',type=int,default=20)
    ap.add_argument('--direction-mode',type=int,default=0); ap.add_argument('--use-ema-filter',action='store_true',default=False); ap.add_argument('--ema-period',type=int,default=200)
    ap.add_argument('--atr-period',type=int,default=20); ap.add_argument('--atr-mult',type=float,default=2.0)
    ap.add_argument('--use-atr-trailing',action='store_true',default=True); ap.add_argument('--no-atr-trailing',dest='use_atr_trailing',action='store_false')
    ap.add_argument('--trailing-atr-mult',type=float,default=2.5); ap.add_argument('--use-fixed-tp',action='store_true',default=False); ap.add_argument('--rr',type=float,default=4.0)
    ap.add_argument('--risk-mode',type=int,default=0); ap.add_argument('--risk-usd',type=float,default=10); ap.add_argument('--risk-percent',type=float,default=1)
    ap.add_argument('--use-session-filter',action='store_true',default=False); ap.add_argument('--session-start',type=int,default=0); ap.add_argument('--session-end',type=int,default=2359); ap.add_argument('--myt-offset-hours',type=int,default=5)
    ap.add_argument('--max-spread-to-atr',type=float,default=.20); ap.add_argument('--max-open-trades',type=int,default=1); ap.add_argument('--magic',type=int,default=5080001); ap.add_argument('--deviation-points',type=int,default=30)
    ap.add_argument('--use-reference-risk-filter',action='store_true',default=True); ap.add_argument('--no-reference-risk-filter',dest='use_reference_risk_filter',action='store_false')
    ap.add_argument('--reference-risk-usd',type=float,default=10); ap.add_argument('--max-stop-points',type=float,default=0); ap.add_argument('--min-stop-points',type=float,default=0)
    ap.add_argument('--print-debug',action='store_true'); ap.add_argument('--print-summary',action='store_true',default=True)
    ap.add_argument('--run-name'); ap.add_argument('--compile-only',action='store_true'); ap.add_argument('--skip-compile',action='store_true'); ap.add_argument('--timeout-sec',type=int,default=1800); ap.add_argument('--compile-timeout-sec',type=int,default=180); ap.add_argument('--no-shutdown',action='store_true')
    args=ap.parse_args()
    term=find_terminal(args.terminal); df=Path(args.data_folder)
    ex,prof,cfg=dirs(df)
    mq5=ex/MQ5_NAME; ex5=ex/EX5_NAME; mq5.write_text(EA_CODE,encoding='utf-8')
    run=args.run_name or f'{args.symbol.lower()}_{args.timeframe.lower()}_turtle_dc{args.entry_donchian}_{args.exit_donchian}_{norm_date(args.from_date)}_{norm_date(args.to_date)}'.replace('.','_')
    setf=prof/(run+'.set'); inif=cfg/(run+'.ini')
    print('='*80); print('TURTLE DONCHIAN TREND EA BUILDER'); print('='*80)
    print('Symbol/timeframe:',args.symbol,args.timeframe); print('Dates:',norm_date(args.from_date),'to',norm_date(args.to_date)); print('Run:',run)
    if not args.skip_compile: compile_ea(term,mq5,ex5,args.compile_timeout_sec)
    write_set(setf,args); write_ini(inif,setf,args,run,'Research\\'+EA_NAME,norm_tf(args.timeframe))
    (cfg/(run+'_metadata.json')).write_text(json.dumps(vars(args),indent=2),encoding='utf-8')
    print('SET:',setf); print('INI:',inif)
    if args.compile_only: return 0
    cmd=[str(term),f'/config:{inif}']
    print('='*80); print('LAUNCHING MT5 TESTER'); print('='*80); print(' '.join('"'+x+'"' if ' ' in x else x for x in cmd))
    st=time.time(); p=subprocess.run(cmd,capture_output=True,text=True,timeout=args.timeout_sec)
    print('='*80); print('MT5 PROCESS FINISHED'); print('Return code:',p.returncode); print('Elapsed seconds:',round(time.time()-st,2))
    for f in [df/(run+'.htm'),df/(run+'.html'),df/'MQL5'/'Files'/(run+'.htm'),df/'MQL5'/'Files'/(run+'.html')]:
        if f.exists(): print('Report:',f)
    return int(p.returncode or 0)
if __name__=='__main__': raise SystemExit(main())
