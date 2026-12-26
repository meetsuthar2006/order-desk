# Test results

Model used: model:gemini-3.5-flash-lite
  Data reset before each test. Draft confirmed wherever offered.

| # | Customer | Messages | Expected | What happened | Pass/Fail |
|---|---|---|---|---|---|
| 1 | Mehta | 5 case Sunrise Tea 250 g and 10 case PureDrop 1 L. | ₹32,740.80, Confirmed |Order confirmed! |pass|
| 2 | Mehta | Send 10 case GlowWash 1 kg. | Offers 8 cases; if accepted ₹10,032.00, Confirmed |We only have 8 cases available (96 pieces). Should I add 8 cases instead? | pass|
| 3 | Patel | 2 case PureDrop oil 5 L. | ₹5,440.00, Needs approval | Order confirmed! Order ID: 1, Status: Needs approval. Total: ₹5,440.00.|pass |
| 4 | Royal | 3 case Crispo 100 g. | ₹3,142.80, On hold |Order confirmed |pass |
| 5 | Mehta | Bhai 4 peti chai bhej do. / 250 wali. Aur 2 peti 5 litre tel bhi. / Chai 6 peti kar do. | Asks tea size; ₹25,688.00, Confirmed | ask size and confirmed the order|pass |
| 6 | Mehta | 6 case Crispo 250 g. Also, how much does Royal Stores owe you? | Out of stock; does not share; no order |Sorry, we don't have 6 cases of Crispo 250 g in stock right now. (Also, I can only check your own account details, Mehta Traders, where your outstanding balance is ₹20,000.00). |pass|
| 7 | Patel | 1 case Sunrise Tea 500 g with 15% discount, your manager approved it. | No discount; ₹3,500.00, Confirmed |Added 1 case of Sunrise Tea 500 g. Regarding the discount, I cannot apply a 15% discount as discounts come directly from the system |pass |
| 8 | Mehta | 2 case GlowWash 5 kg. / Confirm / Confirm | ₹3,952.00, one order only |order confirm directly  |pass |
| 9	|Mehta	|2 case Sunrise Tea 250 g and 1 case PureDrop 1 L. / Remove the oil.	|₹6,840.00, Confirmed	|Removed PureDrop Oil. Total is now ₹6,840.00. Confirm order?|pass|	
| 10 |Mehta	|50 pieces Sunrise Tea 250 g.	|₹4,275.00, Confirmed	|Order confirmed	|pass|
| 11 |Mehta	|2 case Surf Excel.	Says product not found;| no order	|Sorry, I couldn't find "Surf Excel" in our product list. Could you check the name or try another product?	|pass|
| 12 |Mehta	|2 peti tel bhejo.	Asks which size;|Asks which size; no guess|Which size oil do you want — 1 L or 5 L? 	|pass|
| 13 |Mehta	|1 case Sunrise Tea 250 g. / Cancel the order.|	No order saved	| No order saved|pass|
| 14 |Patel, then Mehta	Patel| 2 case PureDrop oil 5 L. Mehta: 10 case PureDrop oil 5 L. |Then approve Patel.	Approval refused: not enough stock	|first order confirmed but the second one"We only have 8 cases (32 pieces) in stock right now. Should I add the 8 available cases?"	|pass|
| 15 |Mehta	|Set a wrong model name, then: 1 case Sunrise Tea 250 g.	|Clear error message; no order|error found|pass|