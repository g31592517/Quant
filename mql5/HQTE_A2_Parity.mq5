//+------------------------------------------------------------------+
//| HQTE_A2_Parity.mq5 - Donchian rule of A2 for MT5's STRATEGY      |
//| TESTER ONLY. Written separately from the Python code, to compare |
//| trades one by one. It refuses to start on any chart.             |
//+------------------------------------------------------------------+
#property version "1.00"
#include <Trade\Trade.mqh>
input int    InEnter = 20;
input int    InLeave = 10;
input int    InAtr   = 20;
input double InStop  = 2.0;
input double InLots  = 0.10;
input string InFile  = "HQTE_parity.csv";
CTrade   trade;
datetime day = 0;
int      want = 0;         // entry still to be sent: 1, -1 or 0
bool     leave = false;    // exit still to be sent
double   dist = 0;

int OnInit()
  {
   if(!MQLInfoInteger(MQL_TESTER)) { Print("Strategy Tester only"); return INIT_FAILED; }
   trade.SetExpertMagicNumber(270001); trade.SetDeviationInPoints(100000);
   trade.SetTypeFillingBySymbol(_Symbol);
   return INIT_SUCCEEDED;
  }
int Side() { if(!PositionSelect(_Symbol)) return 0; return PositionGetInteger(POSITION_TYPE) == POSITION_TYPE_BUY ? 1 : -1; }

void Decide()              // on the closed daily candles, index 1 = the day just closed
  {
   MqlRates r[]; ArraySetAsSeries(r, true); want = 0; leave = false;
   const int need = MathMax(InEnter, InAtr) + 3;
   if(CopyRates(_Symbol, PERIOD_D1, 0, need, r) < need) return;
   double hi = 0, lo = DBL_MAX, xh = 0, xl = DBL_MAX, tr = 0;
   for(int i = 2; i < 2 + InEnter; i++) { hi = MathMax(hi, r[i].high); lo = MathMin(lo, r[i].low); }
   for(int i = 2; i < 2 + InLeave; i++) { xh = MathMax(xh, r[i].high); xl = MathMin(xl, r[i].low); }
   for(int i = 1; i <= InAtr; i++) tr += MathMax(r[i].high, r[i + 1].close) - MathMin(r[i].low, r[i + 1].close);
   dist = InStop * tr / InAtr;
   const double c = r[1].close; const int e = c > hi ? 1 : c < lo ? -1 : 0, s = Side();
   leave = (s > 0 && (c < xl || e < 0)) || (s < 0 && (c > xh || e > 0));
   want = (s == 0 || leave) ? e : 0;
  }

void OnTick()
  {
   const datetime d = iTime(_Symbol, PERIOD_D1, 0);
   if(d != day) { const bool first = day == 0; day = d; if(!first) Decide(); }
   if(leave) { if(Side() == 0 || trade.PositionClose(_Symbol)) leave = false; else return; }
   if(want != 0)
     {
      const double px = want > 0 ? SymbolInfoDouble(_Symbol, SYMBOL_ASK) : SymbolInfoDouble(_Symbol, SYMBOL_BID);
      const double sl = NormalizeDouble(px - want * dist, _Digits);
      if(want > 0 ? trade.Buy(InLots, _Symbol, 0, sl) : trade.Sell(InLots, _Symbol, 0, sl)) want = 0;
     }
  }

void OnDeinit(const int reason)
  {
   if(!HistorySelect(0, TimeCurrent() + 86400)) return;
   const int f = FileOpen(InFile, FILE_WRITE | FILE_CSV | FILE_ANSI | FILE_COMMON, ',');
   if(f == INVALID_HANDLE) return;
   FileWrite(f, "position", "time", "entry", "type", "price", "volume", "profit", "swap", "commission", "reason");
   for(int i = 0; i < HistoryDealsTotal(); i++)
     {
      const ulong t = HistoryDealGetTicket(i);
      if(HistoryDealGetInteger(t, DEAL_TYPE) > 1) continue;
      FileWrite(f, HistoryDealGetInteger(t, DEAL_POSITION_ID), HistoryDealGetInteger(t, DEAL_TIME), HistoryDealGetInteger(t, DEAL_ENTRY),
                HistoryDealGetInteger(t, DEAL_TYPE), DoubleToString(HistoryDealGetDouble(t, DEAL_PRICE), _Digits), HistoryDealGetDouble(t, DEAL_VOLUME),
                HistoryDealGetDouble(t, DEAL_PROFIT), HistoryDealGetDouble(t, DEAL_SWAP), HistoryDealGetDouble(t, DEAL_COMMISSION),
                HistoryDealGetInteger(t, DEAL_REASON));
     }
   FileClose(f);
  }
//+------------------------------------------------------------------+
