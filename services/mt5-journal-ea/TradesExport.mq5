//+------------------------------------------------------------------+
//|                                     BookSmartJournalExport.mq5   |
//|                                                                  |
//|  READ-ONLY TRADE HISTORY EXPORTER                                |
//|                                                                  |
//|  Purpose: write this account's own closed deal history to a CSV  |
//|  file inside the terminal's own MQL5\Files folder, so the trader |
//|  can keep a personal trading journal without retyping every      |
//|  trade by hand.                                                  |
//|                                                                  |
//|  THIS EXPERT ADVISOR DOES NOT TRADE.                             |
//|                                                                  |
//|  It contains no order functions of any kind. There is no         |
//|  OrderSend, no OrderModify, no OrderClose, no PositionOpen and   |
//|  no PositionClose call anywhere in this file, and it does not    |
//|  include <Trade\Trade.mqh> or any other trading library. It      |
//|  therefore has no ability to open, modify or close a position,   |
//|  place a pending order, or alter a stop loss or take profit.     |
//|                                                                  |
//|  It also makes no network request. There is no WebRequest, no    |
//|  socket call and no #import of any DLL, so nothing leaves this   |
//|  machine. The only thing it writes is one local CSV file.        |
//|                                                                  |
//|  Everything it reads is already visible to the account holder in |
//|  the terminal's own History tab. It adds no information and      |
//|  grants no access; it only saves the same records in a format a  |
//|  journal can read.                                               |
//|                                                                  |
//|  Functions used, and this is the complete list:                  |
//|    HistorySelect, HistoryDealsTotal, HistoryDealGetTicket,       |
//|    HistoryDealGetInteger, HistoryDealGetDouble,                  |
//|    HistoryDealGetString, AccountInfoInteger, AccountInfoString,  |
//|    TimeCurrent, TimeGMT, FileOpen, FileWriteString, FileClose.   |
//+------------------------------------------------------------------+
#property copyright "BookSmart - personal trade journal"
#property version   "1.00"

#property description "READ-ONLY trade history exporter. This EA does not trade."
#property description "It writes this account's closed deal history to a local CSV file"
#property description "so the account holder can keep a personal trading journal."
#property description "It contains no order functions, no network calls and no DLL imports."

//--- How far back to export. The whole account life is normally wanted.
input int    InpLookbackDays       = 365;
//--- Output file, written to this terminal's MQL5\Files folder.
input string InpFileName           = "booksmart_journal_deals.csv";
//--- Re-export every N minutes. Set to 0 to export once when attached.
input int    InpExportEveryMinutes = 60;
//--- Write to the shared Common\Files folder instead of this terminal's.
input bool   InpWriteToCommonFolder = false;

//+------------------------------------------------------------------+
//| Wrap a field in quotes so a comma inside it cannot break the CSV |
//+------------------------------------------------------------------+
string CsvQuote(string value)
  {
   StringReplace(value, "\"", "\"\"");
   return("\"" + value + "\"");
  }

//+------------------------------------------------------------------+
//| Read the deal history and write it to the CSV file               |
//+------------------------------------------------------------------+
void ExportDeals()
  {
   datetime now  = TimeCurrent();
   datetime from = (datetime)((long)now - (long)InpLookbackDays * 86400);
   datetime to   = (datetime)((long)now + 86400);   // pad forward so today is included

   if(!HistorySelect(from, to))
     {
      Print("BookSmartJournalExport: HistorySelect failed, error ", GetLastError());
      return;
     }

   int total = HistoryDealsTotal();

   int flags = FILE_WRITE | FILE_TXT | FILE_ANSI;
   if(InpWriteToCommonFolder)
      flags |= FILE_COMMON;

   int handle = FileOpen(InpFileName, flags);
   if(handle == INVALID_HANDLE)
     {
      Print("BookSmartJournalExport: cannot open ", InpFileName, ", error ", GetLastError());
      return;
     }

   //--- Metadata. Every line starting with # is for the reader of the file,
   //--- not part of the table. The journal parser skips them.
   datetime gmt          = TimeGMT();
   long     gmtOffsetSec = (long)now - (long)gmt;

   FileWriteString(handle, "#booksmart_journal_export,v1\n");
   FileWriteString(handle,
                   "#account=" + IntegerToString(AccountInfoInteger(ACCOUNT_LOGIN)) +
                   ",server="  + AccountInfoString(ACCOUNT_SERVER) +
                   ",company=" + AccountInfoString(ACCOUNT_COMPANY) +
                   ",currency=" + AccountInfoString(ACCOUNT_CURRENCY) + "\n");
   //--- The server clock against GMT at the moment of export. The journal needs
   //--- this to file each trade into the correct session; without it every
   //--- timestamp below is ambiguous by whatever offset this broker runs on.
   FileWriteString(handle,
                   "#server_time=" + TimeToString(now, TIME_DATE | TIME_SECONDS) +
                   ",gmt_time="    + TimeToString(gmt, TIME_DATE | TIME_SECONDS) +
                   ",gmt_offset_seconds=" + IntegerToString(gmtOffsetSec) + "\n");
   FileWriteString(handle,
                   "#deals=" + IntegerToString(total) +
                   ",from="  + TimeToString(from, TIME_DATE | TIME_SECONDS) +
                   ",to="    + TimeToString(to, TIME_DATE | TIME_SECONDS) + "\n");

   FileWriteString(handle,
                   "ticket,order_ticket,position_id,time_server,time_msc,symbol,"
                   "type,type_name,entry,entry_name,reason,reason_name,"
                   "volume,price,commission,swap,fee,profit,comment\n");

   int written = 0;
   for(int i = 0; i < total; i++)
     {
      ulong ticket = HistoryDealGetTicket(i);
      if(ticket == 0)
         continue;

      long dealType = HistoryDealGetInteger(ticket, DEAL_TYPE);
      long dealEntry = HistoryDealGetInteger(ticket, DEAL_ENTRY);
      long dealReason = HistoryDealGetInteger(ticket, DEAL_REASON);
      datetime dealTime = (datetime)HistoryDealGetInteger(ticket, DEAL_TIME);

      string line =
         IntegerToString((long)ticket) + "," +
         IntegerToString(HistoryDealGetInteger(ticket, DEAL_ORDER)) + "," +
         IntegerToString(HistoryDealGetInteger(ticket, DEAL_POSITION_ID)) + "," +
         TimeToString(dealTime, TIME_DATE | TIME_SECONDS) + "," +
         IntegerToString(HistoryDealGetInteger(ticket, DEAL_TIME_MSC)) + "," +
         CsvQuote(HistoryDealGetString(ticket, DEAL_SYMBOL)) + "," +
         IntegerToString(dealType) + "," +
         EnumToString((ENUM_DEAL_TYPE)dealType) + "," +
         IntegerToString(dealEntry) + "," +
         EnumToString((ENUM_DEAL_ENTRY)dealEntry) + "," +
         IntegerToString(dealReason) + "," +
         EnumToString((ENUM_DEAL_REASON)dealReason) + "," +
         DoubleToString(HistoryDealGetDouble(ticket, DEAL_VOLUME), 8) + "," +
         DoubleToString(HistoryDealGetDouble(ticket, DEAL_PRICE), 8) + "," +
         DoubleToString(HistoryDealGetDouble(ticket, DEAL_COMMISSION), 2) + "," +
         DoubleToString(HistoryDealGetDouble(ticket, DEAL_SWAP), 2) + "," +
         DoubleToString(HistoryDealGetDouble(ticket, DEAL_FEE), 2) + "," +
         DoubleToString(HistoryDealGetDouble(ticket, DEAL_PROFIT), 2) + "," +
         CsvQuote(HistoryDealGetString(ticket, DEAL_COMMENT));

      FileWriteString(handle, line + "\n");
      written++;
     }

   FileClose(handle);
   Print("BookSmartJournalExport: wrote ", written, " deals to ", InpFileName);
  }

//+------------------------------------------------------------------+
//| Export once on attach, then on a timer if one was asked for      |
//+------------------------------------------------------------------+
int OnInit()
  {
   ExportDeals();

   if(InpExportEveryMinutes > 0)
      EventSetTimer(InpExportEveryMinutes * 60);

   return(INIT_SUCCEEDED);
  }

//+------------------------------------------------------------------+
void OnDeinit(const int reason)
  {
   EventKillTimer();
  }

//+------------------------------------------------------------------+
void OnTimer()
  {
   ExportDeals();
  }

//+------------------------------------------------------------------+
//| Deliberately empty.                                              |
//|                                                                  |
//| An Expert Advisor that trades does its work here, on every       |
//| incoming tick. This one does nothing on a tick, because it has   |
//| no reaction to price at all. It is left in place only because an |
//| Expert Advisor is expected to declare it.                        |
//+------------------------------------------------------------------+
void OnTick()
  {
  }
//+------------------------------------------------------------------+
