# Draft email to Alpha Capital support

**To:** support@alphacapitalgroup.uk
**Attach:** `TradesExport.ex5` and `TradesExport.mq5`

Fill in your account number and name. Put no password in this email.

---

**Subject:** EA pre-approval request - read-only history exporter (no trading) - account [ACCOUNT NUMBER]

Hello,

Please could you pre-approve an Expert Advisor on my account, [ACCOUNT NUMBER]. I have attached the
compiled `.ex5` and the `.mq5` source.

**The EA does not trade.** It reads my own closed deal history and writes it to a CSV file in the
terminal's `MQL5\Files` folder, so I can keep a personal trading journal without retyping every trade
by hand.

The source is short and confirms it: no `OrderSend`, `OrderModify`, `OrderClose`, `PositionOpen` or
`PositionClose` anywhere, no `<Trade\Trade.mqh>` include, an empty `OnTick()`, no `WebRequest` and no
DLL imports. It cannot open, modify or close anything, and nothing leaves my machine. Everything it
reads is already in my own History tab.

I understand "Enable EA" is selected at checkout and that support completes the process. Could you
confirm whether that is applied to my account, and let me know if you need anything further.

Thank you,
[YOUR NAME]

---

**If they refuse:** the journal still works. MT5 History tab, right-click, Report, save as HTML or
XLSX. That is exporting your own data and no published rule touches it. The pipeline reads that
format first for exactly this reason, so a refusal costs the automation and nothing else.

**Keep their written reply.** It is worth more than the EA is.
