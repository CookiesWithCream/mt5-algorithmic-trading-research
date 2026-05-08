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
