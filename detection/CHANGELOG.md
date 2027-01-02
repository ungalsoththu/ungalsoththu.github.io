# Detection changelog

Every change to `grm-detection.json` lands here first: what changed, the lesson that
triggered it, and the eval-set outcome after the change.

## v1.5 — 2027-01-02 · @arasubus candidate + CMRL noise exclusion

**Lesson.** The 2027-01-02 audit found TNSTC riders tagging the TN government-bus brand
account @arasubus (Trichy conductor-misconduct case, Arakkonam 46A non-operation) instead
of or alongside @tnstc_setc — a third channel (after the minister tag) where TNSTC
grievances land without touching the watched handle. CMRL searches meanwhile returned
systematic false positives: @CHN_Metro_Water water-board posts ('Metro Water') and Indian
Railways coach grievances (blankets, Tatkal, TC conduct) that never name the metro. One
KSRTC grievance (rider locked in a bus from 22:30 to 04:00) named neither a state nor a
handle and could not be attributed without guessing.

**Change.** tnstc: added @arasubus to handle_history as a weekly candidate search
(attribute only when TNSTC/SETC is named). search_notes: exclude @CHN_Metro_Water and
rail-coach posts from the cmrl watch; unattributed KSRTC grievances stay unassigned.
No handle repoint, category, include/exclude or reply-rule change.

**Eval.** All 13 labeled complaint cases still classify with the same agency and category
under v1.5 (additive candidate search + exclusion note only); all 7 known-miss drills
still reproduce.

**Evidence.** [@arasubus-tagged conductor complaint](https://x.com/__shrisabari___/status/2138963744575324284)
· [46A case tagging @arasubus](https://x.com/Dai_Bodysoda/status/2138458792736260399)
· [water-board noise sample](https://x.com/CHN_Metro_Water/status/2138222557207962081)
· [rail-coach noise sample](https://x.com/RandomHuman789/status/2138685046781362556)
· [unattributed KSRTC grievance](https://x.com/SasiGopina78462/status/2136885608236953926).

## v1.2 — 2026-10-10 · Chennai handle recovery, broad-name coverage, shared TNSTC/SETC watch

**Lesson.** Zero-result checks found two bad Chennai watch entries: `@drmsrchennai` no longer resolves, while `@DrmChennai` is the active Chennai Division account; `@CumtaChennai` had no profile/activity evidence, while `@CumtaOfficial` identifies as CUMTA and is referenced by Chennai One. The same checks surfaced an untagged Gummidipoondi–Chennai Central delay grievance and a Route 105 MTC live-tracking grievance missed by handle-only searches. A broad TNSTC search also found a passenger report of a slow TNSTC trip. The account `@tnstc_setc` describes itself as TNSTC & SETC, but its official status is not independently linked from a government site; the headlight complaint tagged there does not identify the operator.

**Change.** Repointed Chennai Division and CUMTA to their currently identified profiles and retained the old entries in `handle_history`. Replaced inactive TNSTC/SETC handles with the shared candidate `@tnstc_setc`, preserving the prior handles. Added agency-specific broad search terms and a fourth `{search_term}` search pattern so untagged service grievances are not dependent on a zero-result week. Added an explicit cross-agency rule: search shared accounts once, assign only when the service/operator is identified, and otherwise count the incident once as shared/unassigned. The joint account’s officiality caveat is explicit in the config.

**Detection review.** “Live tracking unavailable,” missed stops, pass issuance/refund failures, and slow journeys fit existing categories; no taxonomy or reply-rule change was needed. An official CMRL QR-ticketing notice and its restoration post, suburban derailment news, a general CUMTA criticism, a lane-change question, praise, and posts outside the exact 09:00 IST cutoff were excluded because they were not in-window passenger grievances matching the include rules. Image-led BMTC cases with no visible description are flagged unverified only where BMTC itself acknowledged a complaint. No hourly scheduler data was used.

**Eval.** Re-checked all 13 labeled complaint cases against the updated watchlist, broad terms, and unchanged inclusion/exclusion rules: every expected agency/category label remains valid. All 3 known-miss drills remain intact: the obsolete Kerala handle returns no results, the MTC legacy handle remains searchable, and praise/feature requests remain excluded. [Evaluation set](https://ungalsoththu.github.io/grm-weekly/eval-set.json).

**Evidence.** [Chennai Division profile](https://x.com/DrmChennai) · [suburban-delay complaint](https://x.com/AswaniK95518339/status/2108052168351834320) · [Route 105 tracking grievance and reply](https://x.com/SmonishaHarish/status/2106986190725583199) · [CUMTA profile](https://x.com/CumtaOfficial) · [Chennai One reference](https://x.com/Chennai_One) · [joint TNSTC/SETC profile](https://x.com/tnstc_setc) · [TNSTC slow-service complaint](https://x.com/KoushikNaarayan/status/2108179293981573168) · [shared headlight complaint](https://x.com/JrsPrabu/status/2108602580171685964).

## v1.1 — 2026-10-03 · stale-handle repair

**Lesson.** The first audits under-counted Chennai and read Kerala as silent. Four of the
ten watchlist handles were stale: `@mtc_chennai` → `@MtcChennai`, `@cmrlchennai` →
`@cmrlofficial`, `@dtc_india` → `@dtchq_delhi`, and `@KSRTC_Kerala` was never the Kerala
agency at all (it is `@keralasrtc`). A week of "no complaints found" was really a dead
watch.

**Change.** Corrected all four handles; added `handle_history` so searches also cover
legacy names riders still tag; added the `zero_complaint_check` rule — a zero week for a
known-active agency triggers a handle-liveness check before it can be reported.

**Eval.** 13 labeled complaint cases + 3 known-miss drills seeded from the 2026-09-26 and
2026-10-03 audits; all cases correctly classifiable under v1.1 rules (legacy-tag thread
`sibin_91/2105505463530063992` recovered via the reply from the current handle).

## v1.0 — 2026-03-30 · initial watchlist

Weekly audit automation created: 10 agencies, 7-day window, complaint/reply detection,
"acknowledged is not resolved" reporting rule.

## v1.3 — 2026-11-07 · reply-side sweep + self-post/news exclusions

**Lesson.** The 2026-11-07 audit's complaint-side searches read zero for Chennai Suburban, yet the
agency's own replies proved five distinct passenger complaint threads in-window — raw-complaint
searches alone undercount agencies that reply but whose complainants are hard to surface. Two
judgment calls also needed codifying: the audit's own @UngalSoththu accountability threads kept
surfacing in agency searches, and the real 3 Nov CMRL AFC-ticketing blackout appeared on X only as
news summaries (DT Next links), never as a first-hand grievance. Kerala KSRTC searches meanwhile
returned Karnataka KSRTC noise (Airavat, V Kaveri, Tumakuru) that must never be attributed to
@keralasrtc.

**Change.** Added a fifth search pattern — a plain `from:{handle}` reply sweep mandated every week
for every agency, not only on zero weeks. Added two exclude rules: posts by the audit's own
@UngalSoththu account, and news summaries/reposts with no first-hand passenger account in the
thread. Added search notes on Karnataka-vs-Kerala KSRTC disambiguation and on @srdmekur1 as a
candidate official-adjacent handle to verify (not added as a watch handle without profile
evidence). No handle or category changes.

**Eval.** All 13 labeled complaint cases still classify with the same agency and category under
v1.3 (changes are additive exclusions/patterns only). All 3 known-miss drills still reproduce:
the obsolete `@KSRTC_Kerala` handle returns zero, the MTC legacy-tag thread remains recoverable
via handle_history, and praise + feature-request posts remain excluded.

**Evidence.** [DRM reply sweep](https://x.com/DrmChennai) · [one of five reply-verified SR
threads](https://x.com/DrmChennai/status/2118353572555624460) · [CMRL blackout news-only
coverage](https://x.com/Raghuvp99/status/2117859528406630498) · [own-account thread
sample](https://x.com/UngalSoththu/status/2117824232637772119) · [Karnataka KSRTC noise
sample](https://x.com/akkitrends/status/2118026830167077191) · [@srdmekur1 candidate reply](https://x.com/srdmekur1/status/2117771360013521216).

## v1.4 — 2026-12-05 · CUMTA caught via Chennai One; KSRTC candidate rejected

**Lesson.** The CUMTA watch had read zero for two consecutive audits, and this week proved why: no
passenger complaint receives a @CumtaOfficial reply, while the ticketing-layer complaints that
CUMTA owns (Chennai One QR stickers missing on most MTC buses, five new MTC routes absent from the
Chennai One app) are replied to by the @Chennai_One service account. A pure @CumtaOfficial search
will keep reporting zero while riders' problems go unanswered. KSRTC Kerala searches again
returned no Kerala-tagged grievances: complaints name no agency handle at all (a bus held until
full for two hours tagged only @KeralaTourism), or tag @KSRTC_Journeys, which profile evidence now
confirms is Karnataka KSRTC's official account — the @srdmekur1 candidate from v1.3 is not KSRTC
either (no bio, unrelated Railways role). Several KSRTC posts are also generalised denunciations
("K stands for killers") with no incident.

**Change.** cumta: added @Chennai_One to handle_history as the service-layer search under the
CUMTA watch, plus search terms "Chennai One app bus ticket" / "Chennai One QR". tnstc: added
Transport Minister tag @TamilanParthib1 as a candidate search (attribute only when TNSTC is named).
ksrtc-kl: added "Kerala KSRTC bus"/"KSRTC bus Kerala delay" terms and recorded @KSRTC_Journeys as a
rejected candidate (Karnataka — excluded from Kerala). Exclude list gains generalised denunciations
with no specific service failure. No new watch agency; count stays at 10.

**Eval.** All 13 original labeled complaint cases still classify with the same agency and category.
Three new complaint labels (MTC K5436 skip-and-app-mismatch attributed to MTC not CUMTA; CUMTA
QR-sticker gap caught via the Chennai_One sweep; KSRTC-KL held-until-full delay recovered by
broad search) and four new drills (CumtaOfficial-only returns zero; @KSRTC_Journeys excluded;
"K stands for killers" excluded; CumtaOfficial+MtcChennai incident counted once) — 16 cases, 7
drills.

**Evidence.** [QR-sticker complaint](https://x.com/yraj89/status/2128438893485990348) · [Chennai
One reply](https://x.com/Chennai_One/status/2128443861340967012) · [KSRTC held-until-full
wait](https://x.com/harishv1993/status/2128989926503117213) · [@KSRTC_Journeys = Karnataka
KSRTC](https://x.com/KSRTC_Journeys) · [TNSTC AC-failure complaint that tags
@TamilanParthib1 but not @tnstc_setc](https://x.com/Arnav_Cbe/status/2127959809387589831).
