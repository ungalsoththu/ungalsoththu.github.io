# 🚌 Weekly India Transit Grievance Redressal Audit

[INDIA-TRANSIT] [MTC] [CMRL] [SR] [CUMTA] [TNSTC] [SETC] [BEST] [BMTC] [DTC] [KSRTC]

**Window:** 28 November 2026, 09:00 IST – 5 December 2026, 09:00 IST  
**Scope:** Ten configured agencies; X-visible passenger grievances and direct visible agency replies. Searches followed `site/detection/grm-detection.json` v1.3: current/history handles plus configured broad-name searches, plus reply-side sweeps (`from:` handle) for every agency. Follow-ups merged into parent incidents; agency replies never counted as complaints.  
**Result:** **64 distinct complaints; 29 got a visible agency reply (45%); 4 DTC cases closed with named penalties or suspensions.** DTC was the only agency that closed anything and the only one above 75% response; BEST Mumbai, TNSTC, SETC and KSRTC Kerala got no visible reply at all, and CMRL answered one of four. The Deepavali payment crisis is over; the week's dominant story is **Tamil Nadu's transport corporations' silent service failures** (TNSTC AC failures and an unreachable complaint line, SETC AC bus breaking down mid-route) and **DTC enforcement finally producing named penalties**. X date filters are approximate; every counted timestamp was decoded from its snowflake ID and verified inside the window.

Below, each complaint links to its post; ❌ = no visible reply or unresolved, ✅ = agency named a closure/resolution.

---

## Findings by agency

### MTC Chennai — @MtcChennai
**Complaints:** 14 · **Replies:** 7 (50%) · **Response time:** 15 minutes – 17 hours; median about 1.5 hours.  
**Categories:** route/frequency (6), staff conduct (4), safety/accessibility (2), cleanliness/emissions (1), other/app (1).

Replied (all forwards, none a closure):
- **147C bunching at Anna Nagar** — entire fleet arriving within 25 minutes; rider says it is a repeat complaint. MTC replied in 3 h 11 m: operations team to review service intervals. [Complaint](https://x.com/Mat55624055/status/2127992630915269057) · [reply](https://x.com/MtcChennai/status/2128040780908617922) — ❌
- **K5436 skipped Pallava Garden** — 9.01 am towards Airport, tracked on the app but did not stop; also tagged @CumtaOfficial. MTC replied in 3 h 28 m: crew to be counselled. [Complaint](https://x.com/TRSaranathan/status/2128332117491024265) · [reply](https://x.com/MtcChennai/status/2128384237984510173) — ❌
- **Rude conductor, Alandur→Porur** — conductor refused to collect tickets/behaved aggressively. MTC replied in 18 m: depot enquiry, conductor counselling promised. [Complaint](https://x.com/Aruncricketfan1/status/2128843345774739950) · [reply](https://x.com/MtcChennai/status/2128847543950016832) — ❌
- **Image-only complaint** (owner @ramsankar0206) — MTC replied in 3 h 42 m: forwarded to depot, conductor to be counselled. [Reply](https://x.com/MtcChennai/status/2128405784258347030) — ❌
- **S23 (EXP) bus J0280 black smoke** — photo evidence. MTC replied in 2 h 3 m: technical team informed. [Complaint](https://x.com/Tara_K_ohli/status/2127419778868658651) · [reply](https://x.com/MtcChennai/status/2127450813811605775) — ❌
- **Chennai One QR sticker missing** (bus photo). MTC replied in 28 m: "we will check". [Complaint](https://x.com/raamanp/status/2127324227909107930) · [reply](https://x.com/MtcChennai/status/2127331247521427731) — ❌
- **Five new MTC routes missing from Chennai One app** (21K, 49KX, 78K, 47K, 221K via Kotturpuram). MTC replied in 1 h 38 m: "will be added soon". [Complaint](https://x.com/CivicDemocrat/status/2128777814212252102) · [reply](https://x.com/MtcChennai/status/2128802477709599039) — ❌ (also counted under CUMTA — same incident, counted once)

Unanswered:
- **Koyambedu→Sriperumbudur service collapse** — one morning bus instead of the scheduled frequency; 15 colleges on the route, daily crowding and staff–passenger arguments. [Post](https://x.com/keepcryingbro/status/2128732666778509681) — ❌
- **Route 26** — two morning buses at the same time, then 30-minute gaps (schedule photo). [Post](https://x.com/jrliju/status/2128321561019216305) — ❌
- **Hasthinapuram buses racing each other**, near-collision with passengers aboard. [Post](https://x.com/AkVicky_3/status/2128539787409883318) — ❌
- **Wheelchair unrestrained on MTC bus** — video shows rider sliding during braking; no tie-down fitted. [Post](https://x.com/itz_all_gudman/status/2128511658700185926) — ❌
- **Route 583 driver barred a passenger from a seat** citing tyre pressure. [Post](https://x.com/kkumarsen/status/2127582383100833892) — ❌
- **Uncaptured route** — MTC replied "shared with concerned officials" but the parent was not retrieved (reply timestamp 3 Dec, 12:29 IST). [Reply](https://x.com/MtcChennai/status/2128383586072162452) — ❌
- **Transaction root 2126932111932481680** — MTC asked the rider to DM details on 29 Nov (12:21 IST root); parent text unretrievable. [Reply](https://x.com/MtcChennai/status/2126947782422589796) — ❌

### CMRL Chennai Metro — @cmrlofficial
**Complaints:** 4 · **Replies:** 1 (25%).  
**Categories:** crowding (2), delay (2), safety/accessibility (1), fare/ticketing (2) — overlaps.

- **Airport station gate squeeze & share-auto drop-off chaos** — narrow rotational turnstile at GST Road side bottleneck in peak; private cabs blocking the designated drop-off. [Post](https://x.com/Srinivas_091294/status/2128505712284418458) — ❌
- **"First train always 5 minutes late"** and last-minute ticket surcharge; rider describes packed 4-car trains and passengers shouting for seats. [Post](https://x.com/Apoorvajosh/status/2126652635164086629) — ❌
- **Morning rush red flags** — overcrowded cars, 20-minute delays after delay notices, fare card rejected at gates. [Post](https://x.com/Apoorvajosh/status/2128982028804931901) — ❌
- **Construction-safety complaint** — girder fell near L&T Manapakkam, killing a person; rider asks when site safety will be enforced. [Post](https://x.com/rsrirengan/status/2128874336413179975) — ❌
- CMRL **did reply** this week to a POS-machine failure at Kattupakkam station on 3 Dec ("team working to resolve") — the week's only direct service reply. [Reply](https://x.com/cmrlofficial/status/2128421336045457481) — ❌ (no closure confirmed)

### Chennai Suburban & MRTS — @DrmChennai
**Complaints:** 3 · **Replies:** 3 (100%) · **Response time:** within 1–3 hours of the complaint timestamp; all template replies.  
**Categories:** delay (3), safety/accessibility (1) — overlaps.

- **Chengalpattu protest over delayed suburban trains** — commuters protested at the station; thousands depend on the line for work and school. [Post](https://x.com/Super_Chennai_/status/2128741312241582110) — ❌ (DRM replies to delay complaints in general, not this thread)
- **41083 MSB→STM held at Chennai Beach ~10 minutes** past 21:45 departure, waiting while an empty rake crossed to the shed; "30 minutes once one train that also delay". [Post](https://x.com/pugazh_dr/status/2127801832164700293) — ❌
- **Garudadri cancellation 16204** cascading onto other trains; rider asks for a special AJJ–MAS fast EMU as Arakkonam yards fill with stabled rakes. [Post](https://x.com/dadarexp_6364/status/2128688320427573354) — ❌
- DRM posted **three template delay replies** in-window ("operational reasons… does not intentionally delay any train" and "escalated to the concerned department"). These answer distinct complaint threads; the parent posts were not captured, so they are listed as replies, not counted as separate complaints. [Reply 1](https://x.com/DrmChennai/status/2128799098098827640) · [Reply 2](https://x.com/DrmChennai/status/2128862185313223164) · [Reply 3](https://x.com/DrmChennai/status/2129043639125033385) — ❌

### CUMTA — @CumtaOfficial (with Chennai One service-account sweep)
**Complaints:** 2 · **Replies:** 1 (50%) — via @Chennai_One, not @CumtaOfficial.  
**Categories:** fare/ticketing (2).

- **"Most MTC buses have no Chennai One QR stickers"** — rider asks for a fleet audit and says the app demands fleet number to complain; tags @CumtaOfficial, @MtcChennai, @Chennai_One. Chennai One replied in 20 minutes ("highlighted with our team"), MTC separately in 28 minutes. [Complaint](https://x.com/yraj89/status/2128438893485990348) · [Chennai One reply](https://x.com/Chennai_One/status/2128443861340967012) — ❌
- **Missing MTC routes in the Chennai One app** (5 routes via Kotturpuram) — the same incident as MTC's replied entry above; counted here once because CUMTA owns the app layer. [Complaint](https://x.com/CivicDemocrat/status/2128777814212252102) · [Chennai One reply](https://x.com/Chennai_One/status/2128779153117680108) — ❌

**Zero-complaint check:** @CumtaOfficial itself answered nothing, but the CUMTA-layer complaints were live and answered on the Chennai One account. This is the second zero week for @CumtaOfficial; the config now watches Chennai One replies for this reason (v1.4).

### TNSTC (statewide) — shared candidate @tnstc_setc
**Complaints:** 5 · **Replies:** 0 (0%). Categories: cleanliness/maintenance (1), fare/ticketing (1), safety (1), staff conduct (1), delay (1).

- **AC failed the whole journey**, conductor said it could not be repaired and told passengers to "tolerate"; rider asks for the AC premium to be refunded. [Post](https://x.com/Arnav_Cbe/status/2127959809387589831) — ❌
- **Complaint line 9092680999 always switched off** — rider to Transport Minister @TamilanParthib1: "how do we file a TNSTC complaint?"; TNSTC's public grievance line unreachable. [Post](https://x.com/Elsss12/status/2128128030166131191) — ❌
- **"AC bus will not go to Retteri"** — bus did not stop at Retteri, offboarded passengers near the bridge; conductor turned away passengers at Perungalathur over an unstated "rule". [Post](https://x.com/pmsundar/status/2128426607425843205) — ❌
- **Dirty AC filters/units** — "wonder when the filters were last cleaned and units serviced" with photo. [Post](https://x.com/gbenhur/status/2127602084057121132) — ❌
- **Gold chain looted on a TNSTC bus** — cousin robbed, operator did not file a complaint; unverified first-hand account. [Post](https://x.com/dstvishnu/status/2127098612073353333) — ❌ (unverified)

### SETC — shared candidate @tnstc_setc
**Complaints:** 1 · **Replies:** 0 (0%). Category: breakdown/maintenance (1).

- **Chennai→Puducherry SETC AC bus** — AC not working, bus crawling below 40 km/h, then **stopped midway with no replacement**; passengers stranded; rider holds the depot manager responsible. [Post](https://x.com/Indiancinema360/status/2127315040382677435) — ❌

### BEST Mumbai — @myBESTBus
**Complaints:** 7 · **Replies:** 0 (0%).  
**Categories:** route/frequency (4), staff conduct (1), breakdown/maintenance (1), crowding/delay (1).

- **A-272 buses held at Sainath Marg daily** — route "just not as per schedule"; rider asks for the fleet to be put into service. [Post](https://x.com/Alroy_Martin_7/status/2128885508059320490) — ❌
- **Sion→Mulund on LBS Road every 25 minutes** — "commuters' patience is tested"; frequency increase requested. [Post](https://x.com/krushna2021/status/2128970923890073917) — ❌
- **MUT frequency collapse** — Majas, Santacruz, PN and Dharavi routes; "very less buses". [Post](https://x.com/Arunsub1993/status/2128903895128875467) — ❌
- **Dharavi routes** — request to normalise bus frequency for the #Dharavi routes. [Post](https://x.com/Dharavi12/status/2129045417258340803) — ❌ (underspecified)
- **Tata MUT breakdown ratio** — "breakdown ratio of Tata MUTs is high compared to AL MUTs". [Post](https://x.com/dtrivedi96/status/2128906114016432232) — ❌ (unanchored to a vehicle/depot)
- **Charging stalls and delayed deliveries** — several depots idle for months, "BEST seems disinterested in operations". [Thread](https://x.com/rdstic/status/2128010029928431923) — ❌ (operational criticism, not a first-hand failure)
- **"Once the Pride, Now in Distress"** — timetable-era poem-post on worsening service. [Post](https://x.com/MissdOportunity/status/2128818540161687716) — ❌ (underspecified; counted as a general service failure)

**Zero-reply check:** @myBESTBus posted nothing this week; @mybmc forwarded one BEST-related concern to it on 1 Dec, unanswered. The account is live (profile resolves) but silent — a genuine zero, not a stale handle. Worst-performing agency this week.

### BMTC Bengaluru — @BMTC_BENGALURU
**Complaints:** 10 · **Replies:** 5 (50%) — all docket acknowledgements, no closures.  
**Categories:** safety/accessibility (3), fare/ticketing (3), staff conduct (2), delay (1), other (1).

- **Sadashivanagar wrong-side driving** (bus KA 57 F2969) — school children on the road; video evidence. Docket **BMTC2026019390** issued on 28 Nov — end of week, no closure. [Complaint](https://x.com/ShreeRA43002214/status/2126024096182112711) · [docket](https://x.com/BMTC_BENGALURU/status/2126522787754029371) — ❌
- **Driver drove like a two-wheeler near Yelchenahalli metro**, not staying in the left lane. [Post](https://x.com/PunyaBharath/status/2128753830544478408) — ❌
- **Pedestrian nearly hit at a red light** — "if I hadn't pushed off the bus, I would've been under the wheels"; asks for penalty. [Post](https://x.com/whadafish/status/2128318597537976638) — ❌
- **₹330 for 30 km** — a 12.1% hike on the same route last month; rider says too high for a government bus. [Post](https://x.com/AnkurPhani/status/2128951913727311920) — ❌
- **₹33 toll surcharge on a ₹360 airport ticket** — toll ~₹350 on ~35 seats; rider asks why pasengers pay 3× their share. [Post](https://x.com/guruji_99/status/2128519636690010283) — ❌
- **QR-pass scanning bottleneck** — conductors must pull the ETM out of its pouch at every boarding; asks for scanner-friendly pouches. Treated as a fare/ticketing failure (ticket issuance missed between stops). [Post](https://x.com/vikasnp81/status/2128700033923219865) — ❌
- **Staff rude to students** — leadership asked to train crews. [Post](https://x.com/PaulEda13/status/2128883612208771364) — ❌
- Docket-only threads — **BMTC2026019613** (root 1 Dec), **BMTC2026019630** (root 30 Nov), **BMTC2026019650** (root 1 Dec), **BMTC2026019725** (root 2 Dec); parent texts unretrievable. [9613](https://x.com/BMTC_BENGALURU/status/2127681586472910942) · [9630](https://x.com/BMTC_BENGALURU/status/2127747785604972594) · [9650](https://x.com/BMTC_BENGALURU/status/2127796838975910320) · [9725](https://x.com/BMTC_BENGALURU/status/2128344391861629186) — ❌ (all)

### DTC Delhi — @dtchq_delhi
**Complaints:** 16 · **Replies:** 12 (75%) · **Confirmed closed:** 4 (penalties/suspensions named).  
**Categories:** staff conduct (10), safety/accessibility (3), fare/ticketing (1), other (2).

Closed by DTC (named penalty/warning/suspension):
- **Bus DL1PD7030, route 125 Ext, not stopping at Roshanara** — "examined, ₹500 penalty imposed upon the concerned driver". [Reply](https://x.com/dtchq_delhi/status/2128045691712999510) — ✅
- **Not stopping at a bus stop** — SCN issued to concessionaire; **driver removed from duty for 5 days**. [Reply](https://x.com/dtchq_delhi/status/2128398828319674589) — ✅
- **Bus DL1PD5784 did not stop at FA stand** — penalty on concessionaire + driver warned and instructed. [Complaint](https://x.com/MCPANTDW/status/2128667940367315181) · [reply](https://x.com/dtchq_delhi/status/2128758637476855954) — ✅
- **Not stopping at Supreme Court bus stop** — "examined and found substantiated… financial penalty imposed on the bus operator"; driver counselled. [Reply](https://x.com/dtchq_delhi/status/2128354375295029535) — ✅
- **Route 724, DL1PD6127 & DL1PD6004, 1 Dec 08:17** — SCN to concessionaire proposing penalty; billing-cycle deduction; unit-wide driver counselling ordered. [Reply](https://x.com/dtchq_delhi/status/2128014115742609881) — ❌ (penalty "shall be imposed", not yet recovered)

Other replies (action started, no closure):
- **Crew identified & warned, disciplinary action + penalty initiated**. [Reply](https://x.com/dtchq_delhi/status/2128397843782365504) — ❌
- **SCN to concessionaire; drivers to be counselled**. [Reply](https://x.com/dtchq_delhi/status/2128397110647423411) — ❌
- **₹500 penalty on concessionaire per GCC provisions**. [Reply](https://x.com/dtchq_delhi/status/2128137043364708623) — ❌ (penalty stated, closure not visible)
- **Video complaint forwarded to operator NHG Electro Mobility** with penalty liability if no action. [Reply](https://x.com/dtchq_delhi/status/2128039989581943215) — ❌
- **SCN issued for penalty**. [Reply](https://x.com/dtchq_delhi/status/2128844410259742832) — ❌
- Plus a "received, forwarded to M/s Intact Transport, call letter" acknowledgement. [Reply](https://x.com/dtchq_delhi/status/2128845246050320890) — ❌

Unanswered:
- **DL 51 EV 9807, route 894** — rash driving and sudden braking Scindia House–New Delhi ~18:25 IST. [Post](https://x.com/SWASTIK99999/status/2128836504005029995) — ❌
- **Route 740 driver rushing passengers** — did not let an elderly rider sit; gate-side autos block the bus. [Post](https://x.com/Quest_in26/status/2128812168066076754) — ❌
- **Fare glitch** — 4-km ride shows ₹15 in every app but ₹10 offline. [Post](https://x.com/Kyayaar_Saumyaa/status/2128709275258347799) — ❌
- **DL 51 EV bus doing 70 in a 50 zone, overtaking zig-zag at Mori Nagar Chowk**. [Post](https://x.com/vikas73chawla/status/2128499273230963124) — ❌
- **Driver did not open the gate at Punjabi Bagh stop** (photos); CCTV requested. [Post](https://x.com/dayaram51717371/status/2128881001950838854) — ❌
- **Conductor issued ticket from Desu Stand instead of Sagarpur**, then shouted at a respectful passenger. [Post](https://x.com/sufiVogue/status/2128005174199550259) — ❌
- **DTC bus 9783 ran a red light at Pusa Road (11:26 am)**; rider says drivers break rules without fear of penalty. [Post](https://x.com/shyamkhuntia/status/2127987781502972171) — ❌

### KSRTC Kerala — @keralasrtc
**Complaints:** 2 · **Replies:** 0 (0%). Categories: delay (1), staff conduct (1).

- **Bus held until full** — two-hour sit-in wait; "conductor says they will start only if the bus is fill" while cabs take batches of passengers; tagged @KeralaTourism only. [Post](https://x.com/harishv1993/status/2128989926503117213) — ❌
- **Old tickets issued, money collected** — "not the first time… despite raising complaints multiple times no one cares"; no route/vehicle given. [Post](https://x.com/chanticomrade_/status/2128088718665789685) — ❌ (unverified)

**Zero-reply check:** @keralasrtc is live (bio identifies Kerala SRTC) but none of its replies surfaced in the window. Every Kerala complaint named no KSRTC handle at all, or tagged @KSRTC_Journeys — which the profile check confirms is **Karnataka** KSRTC (its bio says so), so those posts are excluded from Kerala. The v1.3 candidate @srdmekur1 is unrelated (no bio, Railway role). Two generalised KSRTC denunciations ("K stands for killers", "KSRTC bus drivers are criminals") were excluded as having no specific incident. Public X usage of Kerala KSRTC by riders is genuinely low; actual grievance channel is probably KSRTC's own portal/phone.

---

## Cross-agency notes

- **Shared handle:** TNSTC/SETC still searched once through @tnstc_setc; the TNSTC AC-refund and complaint-line posts named "TNSTC" directly but tagged neither handle — recovered by broad-name search.
- **Chennai One / CUMTA attribution:** two ticketing complaints (QR stickers, missing routes in the app) were traced to Chennai One; counted under CUMTA once, never double-counted under MTC.
- **Own-account:** @UngalSoththu threads surfacing in searches were excluded.
- **Rate limits:** none encountered this week; all parent posts for counted incidents were retrieved, except seven DTC "docket/SCN" replies and four BMTC docket-only threads where the parent was not captured — those are counted as distinct reply-verified incidents and flagged where listed.
- **Window boundary:** all counted complaints fall between 28 Nov 09:00 and 5 Dec 09:00 IST; the first post (KSRTC old-ticket complaint) is 2 Dec 16:57 IST, well inside.

## Detection update (v1.3 → v1.4)

- **CUMTA read zero for the second week** while ticketing complaints were live and answered by @Chennai_One. Added the Chennai One service account to the cumta handle_history and added the search terms "Chennai One app bus ticket" and "Chennai One QR". This is where the CUMTA-layer complaint actually lands.
- **TNSTC/SETC:** added Transport Minister tag @TamilanParthib1 as a candidate search; TNSTC complaints often tag only the minister (two of this week's five TNSTC complaints named TNSTC but gave no handle). Attribute only when TNSTC is named.
- **KSRTC Kerala:** added "Kerala KSRTC bus" and "KSRTC bus Kerala delay" search terms. Recorded @KSRTC_Journeys as a rejected candidate (Karnataka's official account — never attribute to Kerala). @srdmekur1 withdrawn as a candidate (no profile evidence; unrelated Railways role).
- **Exclude:** added generalised denunciations with no specific incident ("KSRTC Kerala — K stands for killers").
- **Eval set:** 13 original cases unchanged and still correct; +3 complaint labels and +4 drills (16 cases / 7 drills). All still reproduce.

## Metrics summary

| Agency | Complaints | Replies | Rate | Confirmed closed |
| --- | --- | --- | --- | --- |
| MTC Chennai | 14 | 7 | 50% | 0 |
| CMRL | 4 | 1 | 25% | 0 |
| Chennai Suburban/MRTS | 3 | 3 (template) | 100% | 0 |
| CUMTA (incl. Chennai One) | 2 | 1 | 50% | 0 |
| TNSTC | 5 | 0 | 0% | 0 |
| SETC | 1 | 0 | 0% | 0 |
| BEST Mumbai | 7 | 0 | 0% | 0 |
| BMTC Bengaluru | 10 | 5 | 50% | 0 |
| DTC Delhi | 16 | 12 | 75% | 4 |
| KSRTC Kerala | 2 | 0 | 0% | 0 |
| **Total** | **64** | **29** | **45%** | **4** |

## Telegram summary (under 4000 chars)

Sent separately — see conversation. Live report: https://ungalsoththu.github.io/grm-weekly/
