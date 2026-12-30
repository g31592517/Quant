//+------------------------------------------------------------------+
//| HQTE_Export.mq5 - script: writes bars (H1 or D1), contract data  |
//| to MQL5\Files. Read-only: contains no trade function. Demo only. |
//| Writes no login, name or balance.                                |
//+------------------------------------------------------------------+
#property version "1.10"

input string InSymbols = "XAUUSD,USA100,EURUSD.Z,GBPUSD.Z,USDJPY.Z,USDCAD.Z,EURUSD,GBPUSD,USDJPY,USDCAD,USA500,USA30,XAGUSD";
input datetime InFrom  = D'2018.01.01';
input int    InSeconds = 120;     // longest wait per symbol for the download
input ENUM_TIMEFRAMES InPeriod = PERIOD_H1;   // hourly, or PERIOD_D1 for the long daily history

string Spec(const string s)
  {
   const string n[] = {"point","tick_size","tick_value","contract","vol_min","vol_step","vol_max","swap_long","swap_short","bid","ask"};
   const ENUM_SYMBOL_INFO_DOUBLE d[] = {SYMBOL_POINT,SYMBOL_TRADE_TICK_SIZE,SYMBOL_TRADE_TICK_VALUE,SYMBOL_TRADE_CONTRACT_SIZE,SYMBOL_VOLUME_MIN,SYMBOL_VOLUME_STEP,SYMBOL_VOLUME_MAX,SYMBOL_SWAP_LONG,SYMBOL_SWAP_SHORT,SYMBOL_BID,SYMBOL_ASK};
   const string m[] = {"digits","spread","stops_level","trade_mode","swap_mode","swap_triple_day","expiration"};
   const ENUM_SYMBOL_INFO_INTEGER i[] = {SYMBOL_DIGITS,SYMBOL_SPREAD,SYMBOL_TRADE_STOPS_LEVEL,SYMBOL_TRADE_MODE,SYMBOL_SWAP_MODE,SYMBOL_SWAP_ROLLOVER3DAYS,SYMBOL_EXPIRATION_TIME};
   string x = "";
   for(int k = 0; k < ArraySize(d); k++) x += ";" + n[k] + "=" + DoubleToString(SymbolInfoDouble(s, d[k]), 8);
   for(int k = 0; k < ArraySize(i); k++) x += ";" + m[k] + "=" + IntegerToString(SymbolInfoInteger(s, i[k]));
   return x;
  }

void OnStart()
  {
   if(AccountInfoInteger(ACCOUNT_TRADE_MODE) != ACCOUNT_TRADE_MODE_DEMO) { Print("HQTE: not a demo account, nothing exported"); return; }
   for(int k = 0; k < 60 && !TerminalInfoInteger(TERMINAL_CONNECTED); k++) Sleep(1000);
   const int log = FileOpen("HQTE\\manifest.txt", FILE_WRITE | FILE_TXT | FILE_ANSI);
   const int all = FileOpen("HQTE\\symbols.txt", FILE_WRITE | FILE_TXT | FILE_ANSI);
   for(int k = 0; k < SymbolsTotal(false); k++)
     { const string s = SymbolName(k, false); FileWriteString(all, s + ";" + SymbolInfoString(s, SYMBOL_PATH) + ";" + IntegerToString(SymbolInfoInteger(s, SYMBOL_TRADE_MODE)) + "\n"); }
   FileClose(all);
   string list[]; const int n = StringSplit(InSymbols, ',', list);
   for(int k = 0; k < n; k++) { MqlRates x[]; if(SymbolSelect(list[k], true)) CopyRates(list[k], InPeriod, InFrom, TimeCurrent(), x); }   // starts all downloads at once
   for(int k = 0; k < n && !IsStopped(); k++)
     {
      const string s = list[k];
      if(!SymbolSelect(s, true)) { FileWriteString(log, s + ";error=unknown symbol\n"); continue; }
      MqlRates r[]; int last = -1, same = 0, got = 0; bool full = false; const uint t0 = GetTickCount();
      while(!IsStopped() && GetTickCount() - t0 < (uint)InSeconds * 1000)
        {
         got = CopyRates(s, InPeriod, InFrom, TimeCurrent(), r);
         same = (got == last && got > 0) ? same + 1 : 0; last = got;
         const datetime srv = (datetime)SeriesInfoInteger(s, InPeriod, SERIES_SERVER_FIRSTDATE);
         full = got > 1 && srv > 0 && r[0].time <= MathMax(InFrom, srv) + 7 * 86400 && r[got - 1].time >= TimeCurrent() - 7 * 86400;
         if(full && same >= 3) break;
         Sleep(1000);
        }
      if(got < 2) { FileWriteString(log, s + ";error=no bars\n"); continue; }
      const int f = FileOpen("HQTE\\" + s + (InPeriod == PERIOD_D1 ? "_D1.csv" : "_H1.csv"), FILE_WRITE | FILE_TXT | FILE_ANSI); const int dg = (int)SymbolInfoInteger(s, SYMBOL_DIGITS);
      // the newest bar is left out while it is still forming; in a closed market it is finished
      const int ready = r[got - 1].time + PeriodSeconds(InPeriod) <= TimeCurrent() ? got : got - 1;
      FileWriteString(f, "time,open,high,low,close,tick_volume,spread,real_volume\n");
      for(int i = 0; i < ready; i++)
         FileWriteString(f, StringFormat("%I64d,%s,%s,%s,%s,%I64d,%d,%I64d\n", (long)r[i].time, DoubleToString(r[i].open, dg), DoubleToString(r[i].high, dg),
                         DoubleToString(r[i].low, dg), DoubleToString(r[i].close, dg), r[i].tick_volume, r[i].spread, r[i].real_volume));
      FileClose(f);
      FileWriteString(log, s + ";bars=" + IntegerToString(ready) + ";complete=" + (full && same >= 3 ? "1" : "0") + ";server_first=" +
                      IntegerToString(SeriesInfoInteger(s, InPeriod, SERIES_SERVER_FIRSTDATE)) + Spec(s) + "\n");
      FileFlush(log);
     }
   FileWriteString(log, "DONE;maxbars=" + IntegerToString(TerminalInfoInteger(TERMINAL_MAXBARS)) + ";build=" + IntegerToString(TerminalInfoInteger(TERMINAL_BUILD)) + "\n");
   FileClose(log); Print("HQTE: export finished");
  }
//+------------------------------------------------------------------+
