# Weekly Context

```mermaid
graph TD
    Start[Week Begins - Monday] --> MonAsian[Monday Asian Session<br/>Weekend events impact<br/>Previous week failed moves may play out]
    
    MonAsian --> MonCheck{Does Monday<br/>continue Friday<br/>trend?}
    
    MonCheck -->|Yes - Continues| TueLonRev[Tuesday London: REVERSES]
    MonCheck -->|No - Reverses| TueLonCont[Tuesday London: CONTINUES trend]
    
    TueLonRev --> TueNYCont[Tuesday NY: CONTINUES]
    TueLonCont --> TueNYRev[Tuesday NY: REVERSES]
    
    TueNYCont --> TueCheck{Tuesday<br/>State?}
    TueNYRev --> TueCheck
    
    TueCheck -->|Ranging| WedLonRange[Wednesday London: RANGING]
    TueCheck -->|NY Reversed<br/>New Trend| WedLonContTrend[Wednesday London: CONTINUES new trend]
    
    WedLonRange --> WedNYNew[Wednesday NY:<br/>STARTS NEW TREND]
    WedLonContTrend --> WedNYRev[Wednesday NY:<br/>REVERSES London trend]
    
    WedNYNew --> ThuCheck{Was Wednesday<br/>ranging?}
    WedNYRev --> ThuCheck
    
    ThuCheck -->|Yes| ThuLonRange[Thursday London: RANGING]
    ThuCheck -->|No| ThuAction[Thursday: Check week strength]
    
    ThuLonRange --> ThuNYRange[Thursday NY:<br/>STARTS FRIDAY TREND<br/>For Friday London continuation]
    ThuAction --> ThuProfit{Week strongly<br/>trending?}
    
    ThuNYRange --> FriPattern
    
    ThuProfit -->|Yes| ThuNYProfit[Thursday NY:<br/>Strong PROFIT TAKING<br/>May set up Friday trend]
    ThuProfit -->|No| ThuNYStrong[Thursday NY:<br/>STRONGER move continues]
    
    ThuNYProfit --> FriPattern[Friday: Profit taking & cooldown]
    ThuNYStrong --> FriPattern
    ThuNYRange --> FriPattern[Friday London:<br/>CONTINUES Thursday NY trend]
    
    FriPattern --> FriEnd[Friday Close]
```

# Supplementary Notes

## 1. End of Week Positioning

### The Friday Dynamic

End of week positioning is driven by **weekend risk aversion** rather than directional conviction. Understanding this distinction is critical for orderflow interpretation.

**Key Characteristics:**

- **Thursday Afternoon (2pm EST onwards):** Early position reduction begins. Traders with shorter time horizons start flattening positions, especially if holding profits from the week.
- **Friday Morning:** Institutional desks assess their weekend exposure limits. Most have risk mandates that restrict position sizes over weekends.
- **Friday Afternoon (12pm-4pm EST):** Progressive flattening accelerates. The closer to 4pm, the more mechanical the closing becomes.

**Orderflow Signatures:**

- **Passive unwinding:** Small, consistent orders on the bid (for longs) or offer (for shorts) rather than aggressive market orders
- **Reduced size:** Average order size decreases Friday afternoon compared to Tuesday/Wednesday
- **Mean reversion bias:** Price tends to gravitate back toward the day's midpoint or VWAP as positions get flattened bilaterally
- **Compressed volatility:** ATR on Friday is typically 60-80% of Wednesday's ATR

**Trading Implications:**

- Breakouts late Friday afternoon have low probability of follow-through
- Range-bound strategies perform better Friday afternoon than trend strategies
- Monday gaps often occur because Friday's close was artificially compressed by position flattening, not true value assessment
- If Friday closes at extremes despite end-of-week mechanics, it signals exceptionally strong conviction (rare but powerful signal)

### The Thursday Setup

Thursday NY session is particularly important because it's the **last high-liquidity session** before weekend positioning concerns dominate.

**What Thursday NY Reveals:**

- If strong directional move occurs Thursday afternoon → institutional money is comfortable holding over weekend (high conviction)
- If ranging/choppy Thursday afternoon → uncertainty about weekend risk (low conviction)
- Profit-taking Thursday often sets Friday's bias: Thursday sells often lead to Friday continuation down as the unwind completes

---

## 2. Auction and Failed Auction Scenarios

As an orderflow trader, understanding auction theory within the weekly context provides edge in recognizing when markets are accepting or rejecting price levels.

### Successful Auctions (Acceptance)

**Definition:** Price moves to a new level and spending time there, generating two-sided trade with balanced volume.

**Weekly Context:**

- **Monday-Tuesday:** Successful auctions here often establish the week's value area. If Monday auctions higher and Tuesday accepts it (trades both sides), that's your weekly reference point.
- **Wednesday:** Auctions that succeed Wednesday often become the week's high/low. The market has "advertised" this level and found acceptance.
- **Thursday-Friday:** Late week successful auctions are rare. If they occur, they're usually completing the week's range extension rather than starting new ones.

**Orderflow Signs:**

- Balanced volume profile at the new level (not just one-time-framing through)
- Both responsive buyers and sellers appearing
- Time spent at the level across multiple hours/sessions

### Failed Auctions (Rejection)

**Definition:** Price attempts to establish value at a new level but is quickly rejected back into prior range.

**Weekly Timing Patterns:**

- **Tuesday London:** Failed auctions are common here when Monday overextended. The reversal logic in your profile is essentially a failed auction at Monday's extreme.
- **Wednesday NY:** Failed breakout attempts here are significant. If Wednesday NY pushes to new highs/lows but closes back in range, Thursday often sees reversal or ranging.
- **Thursday:** Most reliable failed auction day, especially in strong trend weeks. The market attempts one final push, gets rejected, leads to Friday cooldown.
- **Friday:** Failed auctions Friday afternoon are almost certain to reverse or fill Monday. Weekend positioning prevents acceptance.

**Classic Failed Auction Scenarios:**

1. **The Monday Gap Rejection:** Sunday gaps that get immediately rejected Monday Asian often lead to opposite-direction week
2. **Wednesday NY False Break:** Pushes beyond Tuesday's high/low, immediately reverses. Signals Thursday ranging or reversal.
3. **Thursday Exhaustion:** Strong trend week attempts final push Thursday NY, fails, leads to profit-taking completion Friday
4. **Friday Afternoon Trap:** Any extreme reached in last 2 hours of Friday is suspect (weekend mechanics)

**Orderflow Recognition:**

- **Aggressive entry, passive exit:** Large market orders drive price to new extreme, but it doesn't hold; sellers (or buyers) appear immediately
- **Single-print territory:** Price moves through a level with minimal volume, leaving "single prints" that often get filled later
- **Volume spike at extreme:** Capitulation volume at highs (selling) or lows (buying) often marks failed auctions
- **Quick reversal:** Within same session, price returns into prior range (within 1-2 hours for intraday, same day for swing)

### Liquidity Grabs vs Failed Auctions

**Important distinction:**

- **Liquidity grab:** Intentional sweep of stops beyond key level, designed to fail (smart money accumulating opposite direction)
- **Failed auction:** Legitimate attempt to establish value that market rejects (uncertainty, not manipulation)

**How to tell the difference:**

- Liquidity grabs are quick (15-30 minutes max), aggressive, spike volume, then immediate sharp reversal
- Failed auctions develop over hours, show two-sided trade, then gradually fail as one side dominates

---

## 3. Monthly/Quarter End Effects

The final week of a month or quarter operates under different rules due to institutional rebalancing flows.

### Why It Matters

Institutional portfolios (mutual funds, pension funds, ETFs) have **target allocations** they must maintain. If gold is supposed to be 5% of a portfolio and has risen to 6%, they must sell. If it's fallen to 4%, they must buy. These are **mechanical, non-discretionary flows** that override technical analysis.

### Timing Windows

**Month-End:**

- **Calculation Window:** Last 3 trading days of month
- **Execution Window:** Often concentrates on final day, last 2 hours
- **Impact Level:** Moderate (typically $5-20 billion across all assets)

**Quarter-End:**

- **Calculation Window:** Last 5 trading days of quarter
- **Execution Window:** Final 2 days, with concentration in last afternoon
- **Impact Level:** Severe (can be $50-200 billion across all assets)

### Market Behavior Changes

**1. Directional Bias Override**
Your weekly profile patterns become less reliable. A strong trending week may not show Thursday profit-taking if rebalancing flows are in the same direction as the trend.

**Example:** Week is strongly up, Thursday should show profit-taking. But if it's quarter-end and funds need to buy gold for rebalancing, Thursday may continue up instead.

**2. Friday Behavior Shifts**
Instead of position flattening and mean reversion, Friday may show:

- Persistent directional pressure into the close
- Volume spike in final hour (not typical Friday pattern)
- Price closing at extremes rather than mid-range

**3. Wednesday-Thursday Becomes Critical**
Rebalancing desks often do preliminary positioning Wednesday-Thursday before final execution Friday. Watch for:

- Unusual large block orders mid-week
- Price drifting in one direction without clear catalyst
- Volume picking up Thursday afternoon (opposite of normal pattern)

### Gold-Specific Considerations

**Central Bank Buying Patterns:**

- Central banks often execute gold purchases at month-end
- Typically appears as steady bid throughout month's final week
- Can create persistent upward drift that seems technically unjustified
- Watch for: Dips getting bought aggressively with no obvious catalyst

**Asian Central Banks:**

- Often execute during Asian session (particularly month-end)
- Creates Monday Asian strength that persists when it "shouldn't"

### Trading Adaptations

**During Month-End Week:**

- Reduce position size (patterns less reliable)
- Focus on intraday orderflow rather than multi-day patterns
- Be cautious fading moves Thursday-Friday (may be rebalancing)
- Watch for Thursday afternoon persistence (if strong directional move continues into close, likely rebalancing)

**During Quarter-End Week:**

- Expect pattern violations
- Final Friday can move 2-3x normal Friday range
- Consider sitting out or trading only with tight stops
- Best opportunity: Monday of following week often reverts the rebalancing excess

---

## 4. Major News Releases

Scheduled high-impact news releases create **pattern interruptions** that reset the weekly cycle.

### High-Impact Events for Gold

**Tier 1 (Pattern Resets):**

- Federal Reserve meetings and policy decisions (FOMC)
- Non-Farm Payrolls (NFP) - First Friday of month
- CPI/PCE inflation data
- Fed Chair testimony/speeches
- Major geopolitical events (Middle East conflicts, Russia-Ukraine developments)

**Tier 2 (Pattern Modifications):**

- GDP releases
- Retail sales
- PMI manufacturing data
- ECB policy decisions
- Bank of England decisions

### Pre-Release Behavior

**24-48 Hours Before:**

- Market enters "wait mode" regardless of weekly pattern
- Volume decreases
- Ranges compress
- Your Tuesday reversal logic or Wednesday directional moves may not play out if release is imminent

**Orderflow Characteristics:**

- Reduced order size (caution)
- Increased order cancellations (resting orders pulled)
- Range-bound even if pattern suggests directional move
- Option positioning increases (hedging rather than directional betting)

### Post-Release Behavior: The Pattern Reset

**Critical Concept:** After major news, the week effectively **restarts from that point**.

**Examples:**

- **NFP drops Thursday:** Thursday becomes "Monday" for Friday. Friday won't show typical Friday behavior; it'll show Tuesday-like behavior (testing Thursday's new information).
- **FOMC Wednesday afternoon:** Thursday won't follow Wednesday's setup; it becomes a new "Tuesday" (testing the Fed move).
- **CPI Tuesday morning:** Tuesday's normal reversal logic is suspended. Wednesday becomes the new "Monday" for the week's second half.

### Post-Release Trading Framework

**Immediate (0-2 Hours):**

- Volatile, unpredictable
- Often see both directions tested rapidly
- Wait for "acceptance phase"

**Acceptance Phase (2-8 Hours):**

- Market decides on directional response
- **This becomes your new weekly trend starting point**
- Apply Monday logic: Is this establishing new trend or false start?

**Following Day:**

- Treat as "Tuesday" in the pattern
- Test the previous day's move (reversal logic applies)
- London often reverses the initial reaction; NY re-tests it

### Pre-Release Positioning Patterns

**Smart Money Behavior (24 hours before):**

- Flattening of speculative positions
- Increase in hedging activity (options)
- Price often drifts toward round numbers or prior day's close
- If price is at extremes right before release → suspicious (likely positions that will get stopped out)

**Setup Recognition:**

- Pre-release compression = higher probability of explosive post-release move
- Pre-release trending = often reverses after release (over-positioned)

---

## 5. Holiday-Shortened Weeks

When Monday or Friday is a holiday, the weekly pattern doesn't disappear—it **compresses and shifts**.

### Core Principle

The pattern represents **institutional workflow stages**, not calendar days. Remove a stage, and the remaining days inherit multiple functions.

### Monday Holiday (4-Day Week)

**Pattern Shift:**

- **Tuesday becomes Monday:** Apply the Friday trend continuation/reversal logic to Tuesday
- **Tuesday uses Friday's close** as reference, not Monday (since Monday doesn't exist)
- **Wednesday accelerates:** Often shows both Wednesday and Thursday characteristics (both pivot point and profit-taking hints)
- **Thursday becomes Friday:** Weekend positioning starts Thursday afternoon, not Friday afternoon

**Orderflow Clues:**

- Tuesday often has higher volume than typical Tuesdays (pent-up Monday flow)
- Wednesday may be volatile (compressing 2 days of pattern into 1)
- Thursday afternoon shows Friday-like flattening behavior

**Trading Adjustments:**

- Tuesday is high-conviction day (don't fade it lightly)
- Wednesday is make-or-break for the week (most important day)
- Avoid Thursday afternoon new positions (weekend mechanics start early)

### Friday Holiday (4-Day Week)

**Pattern Shift:**

- **Monday-Wednesday:** Follow normal pattern
- **Thursday becomes Friday:** End-of-week positioning starts Thursday, not Friday
- **Thursday (afternoon):** Shows typical Friday afternoon compression and mean reversion

**Orderflow Clues:**

- Wednesday NY may be more aggressive (last chance for moves)
- Thursday opens with gap risk already priced (long weekend ahead)
- Thursday volume drops significantly after 12pm EST (early weekend start)

**Trading Adjustments:**

- Take profits Wednesday NY rather than waiting for Thursday
- Thursday morning may offer opportunity, but afternoon is dead
- Tuesday gap on following week often larger (3-day weekend effect)

### Holiday-Adjacent Weeks

**Week Before Holiday:**

- Friday before a Monday holiday shows even more extreme flattening
- Avoid Friday completely (liquidity dries up)

**Week After Holiday:**

- Tuesday often volatile (two weekends worth of news/events to digest)
- Apply Monday pattern but expect larger ranges

### Major Holiday Periods (Christmas, New Year)

**End of Year (Dec 20-31):**

- Entire 2-week period is suspect
- Institutional money is out; junior traders manage books
- Patterns break down completely
- Volume is 40-60% of normal
- **Best strategy:** Don't trade, or only scalp with tight stops

**Post-Holiday (First Week of January):**

- "January Effect" can override normal patterns
- Tuesday/Wednesday often set tone for entire month
- Higher volatility as institutional money returns
- Fresh capital deployment (new year, new allocations)

---

## 6. Volume Profile Context

*Note: You mentioned not using volume profile, so this section covers how volume concepts interact with your weekly pattern for context only—not as a trading requirement.*

### Why Volume Context Matters (Even If You Don't Trade It)

Volume reveals where **institutional money is committing**, not just where price is going. Understanding this helps interpret orderflow within your weekly pattern.

### Weekly Volume Distribution Pattern

**Typical Week:**

- **Monday:** 80-90% of normal daily volume (Asian session lower, institutions slow to commit)
- **Tuesday:** 110-120% of normal (highest volume day—London/NY both active, institutions positioning)
- **Wednesday:** 100-110% of normal (confirmation phase, still high conviction)
- **Thursday:** 90-100% of normal (profit-taking reduces new entry volume)
- **Friday:** 70-85% of normal (weekend mechanics, position flattening not new positioning)

### What Volume Tells You About Pattern Reliability

**High Volume Confirmation:**

- **Tuesday reversal on high volume:** Reliable, likely to persist Wednesday
- **Wednesday NY move on high volume:** Weekly high/low is probably set
- **Thursday profit-taking on high volume:** Friday cooldown almost certain

**Low Volume Warning Signs:**

- **Tuesday reversal on low volume:** Suspect, may fail Wednesday
- **Wednesday move on declining volume:** Divergence, possible false breakout
- **Thursday strong move on low volume:** Likely to reverse Friday or Monday

### Volume at Failed Auctions

**Successful Auction:** Volume balanced across the price level
**Failed Auction:** Volume spike at the extreme, then sudden drop as price reverses

**Within Weekly Pattern:**

- Monday highs/lows on low volume → likely to be retested
- Tuesday extremes on high volume → likely to hold through Wednesday
- Wednesday climax volume → exhaustion, expect Thursday ranging/reversal
- Thursday volume spike → if in direction of week's trend = continuation; if counter-trend = profit-taking completion

### Session Volume Clues

**Asian Session:**

- Typically 15-20% of daily volume
- Higher than normal Asian volume → significant news/event reaction
- On Mondays: Watch for volume spikes (weekend event absorption)

**London Session:**

- Typically 40-45% of daily volume
- Highest institutional participation
- Tuesday London volume especially important (reversal authenticity check)

**New York Session:**

- Typically 35-40% of daily volume
- If NY volume exceeds London → US institutions have conviction
- If NY volume weak compared to London → European move more reliable

### Volume and Your Key Pattern Points

**Monday Asian Failed Moves Playing Out:**

- Needs higher than normal Asian volume to be legitimate
- Low volume = still not enough interest, may fail again

**Tuesday London Reversal:**

- Must occur on expanding volume (compared to Monday)
- If reversal on declining volume → fake, likely to fail in NY

**Wednesday NY Starting New Trend (when London ranged):**

- Needs volume surge in NY session
- Without volume, it's just a probe, not a new trend

**Thursday Profit-Taking:**

- Should show declining volume as positions unwind
- If Thursday profit-taking on high volume → aggressive, likely to continue Friday

### Value Area Migration (Weekly Context)

**Value Area:** Price region where 70% of volume occurred

**Weekly Migration Patterns:**

- **Strong trend weeks:** Value migrates progressively (Monday value low, Friday value high, or inverse)
- **Range weeks:** Value stays centered; extremes get tested but rejected
- **Failed breakout weeks:** Value shifts toward breakout direction, then reverses back

**Within Your Pattern:**

- If Wednesday NY establishes price beyond Tuesday's value → legitimate move
- If Thursday ranges after strong trend → value consolidating, healthy profit-taking
- If Friday closes outside week's value area → Monday likely gaps back toward value

### Practical Application (Without Trading Volume Profile)

You don't need to chart volume profile, but awareness of these principles helps:

1. **Check if reversals occur on expanding volume** (more reliable)
2. **Notice when price moves without volume support** (suspect)
3. **Recognize session volume anomalies** (Tuesday London light volume = reversal may fail)
4. **Use volume to confirm pattern transitions** (Wednesday NY trend start needs volume surge)

Think of volume as a **confirmation layer** over your weekly pattern. Pattern says "Tuesday London reverses," volume says "yes, and institutional money is behind it" or "not really, this is light and suspect."

---

## Integration: Using These Notes With Your Weekly Pattern

These supplementary areas aren't separate from your core pattern—they **modify, override, or enhance** it depending on circumstances.

**Decision Framework:**

1. **Start with base pattern:** What does the day/session suggest?
2. **Check calendar:** Month-end? Quarter-end? Holiday week? → Pattern modification likely
3. **Check news calendar:** Major release within 24 hours? → Wait for release, then reset pattern
4. **Check Friday/weekend context:** → Is it late Thursday or Friday? Weekend mechanics override pattern
5. **Check volume (if available):** → Does volume confirm the pattern's suggestion?
6. **Look for failed auction signals:** → Is price rejecting a level the pattern suggested it might accept?

**Priority Hierarchy When Conflicts Occur:**

1. Major news releases (highest priority—overrides everything)
2. Quarter-end mechanics (overrides weekly pattern)
3. Month-end mechanics (modifies weekly pattern)
4. Holiday-shortened weeks (shifts pattern timing)
5. End-of-week positioning (modifies Thursday/Friday behavior)
6. Base weekly pattern (foundation, but can be overridden)
7. Volume confirmation (lowest priority—confirms, doesn't dictate)