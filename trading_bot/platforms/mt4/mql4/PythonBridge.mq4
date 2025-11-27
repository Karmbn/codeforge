//+------------------------------------------------------------------+
//|                                                 PythonBridge.mq4 |
//|                      Copyright 2023, Your Name (Jules the Agent) |
//|                                              https://example.com |
//+------------------------------------------------------------------+
#property copyright "Copyright 2023, Your Name (Jules the Agent)"
#property link      "https://example.com"
#property version   "2.00" // Version updated for new features
#property strict

#include <Zmq/Zmq.mqh>

//--- Expert Advisor Inputs
input string  InpRepPort           = "5555";
input string  InpPubPort           = "5556";
input int     InpMagicNumber       = 12345;

//--- Global variables for ZeroMQ
void*  ctx;
void*  rep_socket;
void*  pub_socket;
string rep_addr;
string pub_addr;
bool   is_zmq_initialized = false;

//+------------------------------------------------------------------+
//| Expert initialization function                                   |
//+------------------------------------------------------------------+
int OnInit()
{
   rep_addr = "tcp://*:" + InpRepPort;
   pub_addr = "tcp://*:" + InpPubPort;

   ctx = Zmq_Ctx_New();
   if(ctx == NULL) return(INIT_FAILED);

   rep_socket = Zmq_Socket(ctx, ZMQ_REP);
   if(rep_socket == NULL || Zmq_Bind(rep_socket, rep_addr) < 0) {
      Alert("Failed to create or bind REP socket.");
      Zmq_Ctx_Destroy(ctx);
      return(INIT_FAILED);
   }

   pub_socket = Zmq_Socket(ctx, ZMQ_PUB);
   if(pub_socket == NULL || Zmq_Bind(pub_socket, pub_addr) < 0) {
      Alert("Failed to create or bind PUB socket.");
      Zmq_Close(rep_socket);
      Zmq_Ctx_Destroy(ctx);
      return(INIT_FAILED);
   }

   is_zmq_initialized = true;
   Print("PythonBridge EA v2.0 initialized. Listening on ports ", InpRepPort, " and ", InpPubPort, ".");
   EventSetTimer(1);
   return(INIT_SUCCEEDED);
}

//+------------------------------------------------------------------+
//| Expert deinitialization function                                 |
//+------------------------------------------------------------------+
void OnDeinit(const int reason)
{
   EventKillTimer();
   if(is_zmq_initialized) {
      Zmq_Close(rep_socket);
      Zmq_Close(pub_socket);
      Zmq_Ctx_Destroy(ctx);
      Print("PythonBridge EA deinitialized.");
   }
}

//+------------------------------------------------------------------+
//| Expert tick function (not used for primary logic)                |
//+------------------------------------------------------------------+
void OnTick() {}

//+------------------------------------------------------------------+
//| Timer function (for non-blocking command checks)                 |
//+------------------------------------------------------------------+
void OnTimer()
{
   if(!is_zmq_initialized) return;

   string request_str;
   if(Zmq_Recv(rep_socket, request_str, ZMQ_NOBLOCK) > 0) {
      Print("Received command: ", request_str);
      string response_str = ProcessCommand(request_str);
      // Sending large data might take time, hence no complex error handling here.
      Zmq_Send(rep_socket, response_str);
      Print("Sent response preview: ", StringSubstr(response_str, 0, 100)); // Log only a preview
   }
}

//+------------------------------------------------------------------+
//| Command processing logic                                         |
//+------------------------------------------------------------------+
string ProcessCommand(string command)
{
   string parts[];
   StringSplit(command, '|', parts);
   string action = parts[0];

   // --- Command: GET_HISTORICAL_DATA ---
   if(action == "GET_HISTORICAL_DATA" && ArraySize(parts) == 4) {
      string symbol = parts[1];
      int timeframe = StringToInteger(parts[2]);
      int count = StringToInteger(parts[3]);
      return GetHistoricalData(symbol, timeframe, count);
   }

   // --- Command: GET_OPEN_POSITIONS ---
   if(action == "GET_OPEN_POSITIONS" && ArraySize(parts) == 2) {
      return GetOpenPositions(parts[1]);
   }

   // --- Command: PLACE_ORDER ---
   if(action == "PLACE_ORDER" && ArraySize(parts) == 6) {
      return PlaceOrder(parts[1], parts[2], StringToDouble(parts[3]), StringToInteger(parts[4]), StringToInteger(parts[5]));
   }

   // --- Command: GET_ACCOUNT_INFO ---
   if(action == "GET_ACCOUNT_INFO") {
      return "SUCCESS|" + DoubleToString(AccountBalance(), 2) + "|" + DoubleToString(AccountEquity(), 2);
   }

   return "ERROR|Unknown command";
}

// --- Historical Data Function ---
string GetHistoricalData(string symbol, int timeframe, int count)
{
   string csv_data = "time,open,high,low,close,volume\n"; // Header

   // Ensure data is available
   int bars = Bars(symbol, timeframe);
   if(bars < count) {
      return "ERROR|Not enough historical data available.";
   }

   for(int i = 0; i < count; i++) {
      datetime time = iTime(symbol, timeframe, i);
      double open = iOpen(symbol, timeframe, i);
      double high = iHigh(symbol, timeframe, i);
      double low = iLow(symbol, timeframe, i);
      double close = iClose(symbol, timeframe, i);
      long volume = (long)iVolume(symbol, timeframe, i);

      csv_data = csv_data +
                 TimeToString(time, TIME_DATE|TIME_SECONDS) + "," +
                 DoubleToString(open, _Digits) + "," +
                 DoubleToString(high, _Digits) + "," +
                 DoubleToString(low, _Digits) + "," +
                 DoubleToString(close, _Digits) + "," +
                 IntegerToString(volume) + "\n";
   }
   return "SUCCESS|" + csv_data;
}

// --- Open Positions Function ---
string GetOpenPositions(string symbol)
{
   string positions_data = "ticket,symbol,type,volume,profit\n"; // Header
   int total_positions = 0;

   for(int i = OrdersTotal() - 1; i >= 0; i--) {
      if(OrderSelect(i, SELECT_BY_POS, MODE_TRADES)) {
         if(OrderSymbol() == symbol && OrderMagicNumber() == InpMagicNumber) {
            positions_data = positions_data +
                             IntegerToString(OrderTicket()) + "," +
                             OrderSymbol() + "," +
                             IntegerToString(OrderType()) + "," + // 0=BUY, 1=SELL
                             DoubleToString(OrderLots(), 2) + "," +
                             DoubleToString(OrderProfit(), 2) + "\n";
            total_positions++;
         }
      }
   }
   return "SUCCESS|" + IntegerToString(total_positions) + "|" + positions_data;
}

// --- Place Order Function ---
string PlaceOrder(string order_type, string symbol, double volume, int sl_points, int tp_points)
{
   int cmd = (order_type == "buy") ? OP_BUY : OP_SELL;
   RefreshRates();
   double price = (cmd == OP_BUY) ? MarketInfo(symbol, MODE_ASK) : MarketInfo(symbol, MODE_BID);
   double point = MarketInfo(symbol, MODE_POINT);
   double sl = (sl_points == 0) ? 0 : ((cmd == OP_BUY) ? price - sl_points * point : price + sl_points * point);
   double tp = (tp_points == 0) ? 0 : ((cmd == OP_BUY) ? price + tp_points * point : price - tp_points * point);

   int ticket = OrderSend(symbol, cmd, volume, price, 3, sl, tp, "PythonBridge", InpMagicNumber, 0, clrNONE);

   if(ticket > 0) {
      return "SUCCESS|" + IntegerToString(ticket);
   } else {
      return "ERROR|" + IntegerToString(GetLastError());
   }
}
//+------------------------------------------------------------------+
