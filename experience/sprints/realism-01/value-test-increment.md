# R27 value-test increment

2 December 2026 · **Plan agreed with the user on 2 Dec 2026 (decisions D1–D10, §6).**
Execution starts Mon 7 Dec. Backlog row R27 in [backlog.md](backlog.md); it follows
the R23–R26 increments in this sprint. Prepared from the
[handover](https://github.com/PaperStrange/TourGuideAI/blob/master/docs/handOff/agent-handover.md),
the [backlog](backlog.md) (R01–R26), the
[December competitive landscape](research/competitive-landscape-20261202.md) and a
[hands-on review of the published site](../../evidence/realism-01/hands-on-review/README.md).

## 1 · Goal

**Get the first human evidence on whether a real place is better experienced in
live 3D than in a matched photo/story version.** Keep a bounded engineering track
on the open 4 MiB first-view gate.

Proposed dates: **Mon 7 Dec – Fri 18 Dec 2026** (two weeks, ending before the holidays).

## 2 · Why this focus

1. **The decisive test has never run.** The Borrow-someone's-eyes A/B was approved
   on 7 Oct 2026. R14 (devices and participants) is still "unarranged". R01–R26 then
   delivered technical evidence only: realism, recovery, transport and allocation.
2. **The market makes realism alone a weak bet.** Google (Immersive Navigation),
   Amap (导航Live) and generated-world tools (Marble 1.1) are moving into real-place
   3D at a scale we cannot match. People still pay for a specific human guide's
   view of a place: VoiceMap authors, and Kyoto livestream tours at JPY 3,500–10,500.
3. **The route work is blocked on sources, not engineering.** R24 and R25 found no new
   qualifying free ground or eastward imagery. More engineering on the route
   cannot proceed until new inputs exist.
4. **The byte gate is now small and concrete.** The hosted first view is 299,448 bytes
   (6.7%) over 4 MiB. It is worth one time-boxed attempt, not a whole sprint.
5. **The test vehicle mostly exists.** The hands-on review found that `perspective.html`
   already has both arms (Walk & look / Map & story), notes, saving, sharing and
   EN/ZH. What it lacks: real photographs in the story arm (it shows the same 3D
   render) and a recognisable 3D arm. The pre-sprint [code review](../../evidence/realism-01/pre-sprint-code-review/README.md)
   found and fixed two defects that would have corrupted test data.

## 3 · Work tracks

| ID | Track · owner | Deliverable | Exit evidence |
| --- | --- | --- | --- |
| R27-A | Product / QA | Formative test protocol and sessions: **2–4 people** (user-confirmed capacity), ~30 min each, counterbalanced order of the two variants. **Protocol drafted 2 Dec:** [value-test-protocol.md](value-test-protocol.md), for the user's review. Community members may join if available; the count is reported as is. Record device, Kyoto/game familiarity and relationship to the author. | Per-participant notes: freely chosen continuation, what they noticed, whether they framed/wrote something, load or control failures kept separate from loss of interest. No statistics claimed. |
| R27-B | Interface / content | **Variant 3D, extending `perspective.html` Walk & look:** one shared look (the author's camera position and a short remark; see "Shared remark" below), then the existing "keep a view + sentence" action. The scene follows decision D7. The "Read the studio's thought" button and "Studio sample" label must name the remark's real author (AI guide or contributor). Surface-viewer findings 4–6 from the pre-sprint review are already fixed and verified. Remark positions lie outside the walkable area, so the shared look uses a fixed camera or the "look closer" jump. | EN/ZH, desktop and phone layouts; automated browser checks; Pages bytes verified as in previous releases. |
| R27-C | Interface / content | **Variant story/photo, extending `perspective.html` Map & story:** replace the synthetic "illustrated view" with the licensed Panoramax photographs of the same spot, keeping the map, the author remark and the same save action. | Same checks as R27-B; matched text and sources, attribution CC BY-SA 4.0 retained. |
| R27-G | Interface / QA | **Test-page integrity (redefined 2 Dec).** The original item, a clean first visit on the homepage, was dropped: the `/api/health` 404 is designed fallback and the nearby-places error was this container's Wikipedia throttling (see [hands-on review](../../evidence/realism-01/hands-on-review/README.md) H4). It was replaced by the two `perspective.html` defects the [pre-sprint review](../../evidence/realism-01/pre-sprint-code-review/README.md) confirmed. **Done before the sprint:** a returning participant's trial assignment is kept, and re-saving records the current framing. Moderators reset the page between participants on a shared device. | New browser checks fail on the old code and pass on the fixed code; fix released with the R27-B/C package. |
| R27-D | Asset / rendering | One time-boxed (2 days) lossless first-view reduction trial against the complete ledger, as the handover specifies. Failed trials listed in the handover are not repeated. **If the gap remains,** prepare one explicit lossy candidate (user decision D3): name the encoding and settings, list what changes, and produce before/after renders at the same camera positions plus the byte ledger. | Gate passed losslessly, **or** a lossy candidate the user reviews and accepts or rejects. The lossless release stays published until the user accepts. |
| R27-E | Research / delivery | Fold this market review into `experience/sprints/realism-01/research/competitors.md`. Whether to refresh the `master` handover after the sprint is to be confirmed with the user (D8). | Committed docs. |
| R27-F | Product | Two physical device profiles for R14, using phones that participants and the user already own. | Device model, OS and browser recorded per session. A first real-device observation of the demo. |

### Shared remark: two stages (user decision D4)

1. **Stage 1, AI-authored:** a professional AI agent writes the first remark and
   chooses the view. Both variants show the label *"Written by an AI guide"* (EN)
   / *"由 AI 导览撰写"* (ZH). It tests readability and interest, not human connection.
2. **Stage 2, real contributor:** a member of the team's DC community writes their
   own remark and view with explicit consent to show it. It is added to both
   variants under their chosen name.

Each session records which remark the participant saw. AI-authored and real
remarks are never presented as each other.

#### Stage-1 authoring checks (D9)

The user asked for both **reliability** and **lively, local expression**. The
delegated subagent drafts 2–3 short EN/ZH remarks for the Shijō–Karasuma spot.
Before anything ships, the delivery lead checks each one:

| Check | Rule |
| --- | --- |
| Grounded | Every factual phrase (building name, date, function, what is visible) traces to the licensed Panoramax photographs, the `city-packs/kyoto-shijo` records or a cited public source. Unsupported claims are cut, not softened. |
| Visible | The remark points at something a participant can actually see from the chosen camera position in both arms. |
| Local voice | Concrete, sensory, the way someone who walks there would say it: a texture, a sound, a habit of the street. Authentic Japanese place names and signage kept as written. No brochure adjectives. |
| Natural ZH | The Chinese text is written as Chinese, not translated word for word, in Simplified script. |
| Honest frame | Labeled "Written by an AI guide" / "由 AI 导览撰写". No invented personal visit ("when I was there…"). |
| User approval | The user picks or approves the remark shown to participants. |

**Status 2 Dec:** three candidates are in [remark-drafts-20261202.md](research/remark-drafts-20261202.md), all
about the Kyoto Mitsui Building corner seen across 四条烏丸 from Panoramax positions
68–71. The delivery lead checked the address and 1984 completion against the
building manager's page, the OSM date in `city-packs/kyoto-shijo/places.json`, and
that photo rank 70 shows what Candidate A describes. **Selected 2 Dec: Candidate A,
with 乌丸 in Chinese and "Shijō–Karasuma" in English** (D11, D12); final text is at
the top of the drafts file.

### Structure contrast: offer to continue (D14, D15)

The question behind "one moment or three" is **whether one borrowed look is
enough, or whether a short sequence carries people further**. With 2–4
participants, splitting them by structure would leave one person per condition.
Instead every participant starts with the single moment, and the page **offers**
the sequence. Choosing to continue is the observed measure.

```mermaid
flowchart LR
    A[Remark A · Mitsui corner<br/>single moment] --> O{"Two more moments nearby:<br/>continue?"}
    O -- Continue --> B[Moments 01 crossing + 03 Daiya<br/>AI-written remarks]
    O -- Finish here --> R[Recall and reflection]
    B --> R
```

| Element | Rule |
| --- | --- |
| Start | The chapter opens on the Mitsui moment with remark A. The other two moments are not shown until the offer is accepted. |
| Offer | After the participant reveals remark A and either saves or moves on, a neutral offer: "Two more moments nearby" / "附近还有两个视角", with **Continue** / **Finish here**. Neither button is styled as the default. |
| Authorship (D15) | Moments 01 (crossing) and 03 (Daiya) get **AI-written** remarks, drafted by a subagent with the same checks as remark A and approved by the user, so authorship is constant in the session. Status 3 Dec: three candidates per moment in [remark-drafts-continuation-20261203.md](research/remark-drafts-continuation-20261203.md); the recommended pair passed the delivery-lead checks and **was selected: AR-2 and D-1** (D16, D17). The Daiya building is covered by licensed panoramas (ranks 58, 59, 72), so no subject change is needed. |
| Camera (D18) | For all three moments the shared look uses the photograph's viewpoint in both arms: position 70 for remark A, licensed panorama `c76c8058` at the crossing for moments 01 and 03. In 3D this is a fixed camera; walking resumes afterwards. |
| Which arm | The offer is observed in the **first arm** only. The second arm opens with the single moment and no offer (`continue=0`), so the media comparison stays matched. |
| Recorded | In the page's trial record and feedback export: offered (time), accepted / declined, response time. The moderator notes the reason if spoken and which moments were viewed. |
| Recall | After the first arm, ask specifically about the Mitsui corner as well as the open question, to see whether attention on remark A holds when it is one of three. |
| Claim limit | Continuation is **wanting more after A**, not a fair satisfaction comparison: the sequence is always seen second. Results are reported per person, e.g. "3 of 4 continued; reasons…", with no rate. If interest is mixed, a randomised split via the Discord stage can follow in R28. |

```mermaid
gantt
    title R27 proposal (7–18 Dec 2026)
    dateFormat  YYYY-MM-DD
    axisFormat  %d %b
    section Product / QA
    Protocol and recruitment         :a1, 2026-12-07, 3d
    Sessions                          :a2, 2026-12-14, 4d
    Synthesis and direction note      :a3, 2026-12-18, 1d
    section Interface / content
    AI-authored remark and shared look :b0, 2026-12-07, 2d
    Community contributor remark      :b3, 2026-12-09, 5d
    Variant 3D                        :b1, 2026-12-08, 4d
    Variant story/photo               :c1, 2026-12-08, 3d
    Clean first visit (R27-G)         :g1, 2026-12-07, 1d
    Publish and verify both           :b2, 2026-12-11, 1d
    section Asset / rendering
    Lossless first-view trial         :d1, 2026-12-07, 2d
    section Research / delivery
    Competitor board and handover     :e1, 2026-12-16, 3d
```

## 4 · Out of scope for R27

- Extending the Kyoto route eastward or adding new free-source reconstruction
  trials (parked until new qualifying inputs exist).
- Multiplayer "Together" walking. Meta switched off shared Hyperscape worlds in
  May 2026, so this needs its own evidence first.
- New cities, AI itinerary generation, booking, paid capture, supplier contact,
  paid hosting.
- Generated scene fill (e.g. Marble) inside the real place. It may be evaluated
  later for clearly labeled context only.

## 5 · How the result is used

```mermaid
flowchart TD
    S[R27 sessions] --> Q{Did 3D add enjoyment or noticing<br/>beyond the story/photo version?}
    Q -- Clearly yes --> Y[R28: resume route work for selected<br/>chapters; plan source acquisition]
    Q -- No clear difference --> N[R28: story/photo-first journey,<br/>3D only for selected moments]
    Q -- Mixed or blocked by load/controls --> M[R28: fix the friction found,<br/>repeat with new participants]
```

This is a formative signal for the next decision, not statistical proof. Whatever
the outcome, record production time for each variant. Cost per accepted chapter is
part of the decision.

## 6 · Decisions needed from the user

| # | Decision | Options | Draft recommendation |
| --- | --- | --- | --- |
| D1 | Sprint focus | (a) value test + bounded perf; (b) continue the handover's engineering order (payload, then route); (c) pivot now to story-first | **Decided: (a)** |
| D2 | Participants | Who can join sessions in 14–17 Dec, remote or in person | **Decided: 2–4 people** |
| D3 | 4 MiB gate if the lossless trial does not close it | (i) accept a stated, reviewed lossy trade-off; (ii) count the initial photograph separately and document it; (iii) keep the gate open and move on | **Decided: (i)**, reviewed by the user before release. **Outcome 10 Dec:** after reviewing the [q98 candidate](../../evidence/realism-01/connector-surface-lossless/README.md), the user **rejected it**. The release stays lossless, and the 4 MiB first-view gate stays open as a known exception (4,493,752 bytes hosted). |
| D4 | Author of the shared remark | Real contributor, or a labeled team-authored example | **Decided: both, in stages.** AI agent first (labeled), then a real contributor from the DC community |
| D5 | Chinese script | Simplified only, or also Traditional (Taiwan/HK arrivals to Japan grew in 2026 while mainland arrivals fell ~56%) | **Decided: EN + Simplified Chinese for now.** Revisit if participants or community members read Traditional Chinese |
| D6 | Sprint length and dates | 1 week or 2 weeks | **Decided: 2 weeks, Mon 7 – Fri 18 Dec 2026** |
| D7 | Scene for the 3D arm | (a) the existing walkable Shijō street; (b) the captured Kyoto surface; (c) (a) for walking, with (b) as a "look closer" moment at the same spot | **Decided: (c).** Frame the surface so empty areas are not the first impression |
| D8 | Where the plan lives | `master` handover, implementation branch, or session branch | **Decided: with the implementation** on `chore-sow-delivery-plan`, as this increment file in `experience/sprints/realism-01/` (repository naming: `*-increment.md`, research under `research/` with `-YYYYMMDD`, evidence under `experience/evidence/realism-01/<topic>/`). The user waived the handover's publish-to-`master`-first step for R27 |
| D9 | Which AI writes the stage-1 remark | This session, a named agent, or candidates to choose from | **Decided: a delegated subagent drafts it.** See "Stage-1 authoring checks" below |
| D10 | How a DC community contributor submits | Via the site or by message | **Decided: Discord, via the site.** The contributor uses the perspective page's "keep a view + sentence" and share link, then posts the link in the Discord server with consent to show it |
| D11 | Stage-1 remark | Candidates A, B, C in the [drafts](research/remark-drafts-20261202.md) | **Decided: A** ("first look", position 70, the Mitsui corner) |
| D12 | Chinese spelling of the crossing | 烏丸 or 乌丸 | **Decided: 乌丸** in Chinese UI text, matching the existing UI; Japanese proper names keep 烏丸. English uses "Shijō–Karasuma" (lesson L07) |
| D13 | Session protocol | Approve or change the [protocol](value-test-protocol.md) | **Approved 10 Dec**, with: raw notes private and only the synthesis public, because the repository is public (D13a); the user moderates every session in English (D13b); unverified lines kept open as release-gate checks G1–G8 at the K7 go/no-go (D13c) |
| D14 | One moment or three | Offer to continue; random split via Discord; both in stages; full 2×2 | **Decided 3 Dec: offer to continue** (see "Structure contrast") |
| D15 | Authorship of moments 01 and 03 | All AI-written, or keep the studio remarks | **Decided 3 Dec: all AI-written**, with the same checks and user approval as remark A |
| D16 | Remark for moment 01 (crossing) | AR-1, AR-2, AR-3 in the [continuation drafts](research/remark-drafts-continuation-20261203.md) | **Decided 3 Dec: AR-2** (both buildings share 長刀鉾町; the street as the middle of a 両側町) |
| D17 | Remark for moment 03 (Daiya) | D-1, D-2, D-3 | **Decided 3 Dec: D-1** (1925 bank, 1998 preservation request, 2007 building, two columns again) |
| D18 | 3D camera for moments 01 and 03 | Match the photo's viewpoint, or keep the current 3D spots | **Decided 3 Dec: match the photo** (`c76c8058`), as for remark A |
| D19 | Organisation names in Chinese | Simplified or Japanese form | **Decided 3 Dec: Simplified** (三菱银行, 日本建筑学会); place names quoted from addresses keep their written form |
| D24 | Moderator script after the walkthroughs | Keep the approved script, or revise it from the agents' findings | **Approved 10 Dec: revise.** Recall asks about "the building at the first stop"; recall happens away from the screen; the reflection step says how to open it; the second arm is introduced as "a second, shorter way to see the first stop"; the comparison offers "neither"; the close asks for the feedback file and replaces "a sentence for the next visitor" with a spoken sentence for a friend; a bilingual button glossary is added. See the [protocol](value-test-protocol.md). |
| D25 | Publishing without K4 and K5 | Publish the fixed test page for a pilot on 15 Dec, or wait for the photo version and matched cameras | **Approved 14 Dec: publish for a pilot.** The scheduled sessions for 10–11 Dec never ran, so K4 and K5 were not built. The user brings Discord members in on 15 Dec. Published as `e185fa5` ([release record](../../evidence/realism-01/perspective-release/README.md)); G2 and G3 not met; the pilot does not answer the 3D-versus-photo question |

## 7 · Risks

| Risk | Mitigation |
| --- | --- |
| Too few participants (2–4 confirmed) | Run with whoever is available; report the count as is; no percentages. Treat R27 as one formative round and plan a second round in R28 |
| Community contributor not ready in time | Run stage-1 sessions with the labeled AI remark; add the real remark when it arrives |
| The 3D variant loses on load time rather than experience | Record load/control failures separately (protocol already requires this) |
| Story/photo variant is weaker by construction | Give it the same author, text, sources and keep/share action; use a polished layout |
| Free-source rights for the photos | Reuse the existing Panoramax CC BY-SA 4.0 sources and attribution records |
| Homepage weight (21.4 MB first load) hurts the community-link stage | Send community members the `perspective.html` link (0.6 MB) rather than the homepage; plan homepage weight for R28 |
| 3D camera registration for D18 | Panorama GPS positions are about 8 m off from where the photos show the camera. Align each fixed 3D camera by matching the 3D render to the photograph, and record the method and the remaining offset |

## 8 · Readiness and kickoff

### Readiness check · 4 December 2026

Run on a **clean checkout** of `chore-sow-delivery-plan` at `0afef7f`, so nothing
depends on a local workspace.

| Check | Result |
| --- | --- |
| `npm ci` in `experience/` | Installs cleanly |
| Unit tests | 238 / 238 pass |
| Repository gates | 17 / 17 pass |
| Realism verifier | Passed: 121 documents, 1,125 relative links |
| Production build (`vite build`) | Passes |
| Perspective browser suite | 88 / 88 pass |
| Licensed photos for the three moments | `connector-surface-review/package/surface/source/rank-70.jpg` and `connector-rig-review/package/records/c76c8058-…-sd.jpg` are tracked |
| Live site | Pages `bbd87fb` unchanged; `perspective.html`, the Kyoto surface preview and the homepage return 200 |
| Remark texts | A, AR-2 and D-1 final in EN and ZH (D11, D16, D17) |

Environment notes for any session that executes R27:

- Keep `TMPDIR` short (for example `<repo>/artifacts/t`); a long path makes Chromium
  abort with "Socket path too long".
- Point `EXPERIENCE_QA_CHROMIUM` at an installed Chromium. The surface release QA
  harness expects `/usr/bin/chromium`; in a cloud container, link that path to the
  pre-installed browser (a container-only change).
- Install the verifier's pinned Python packages into ignored `artifacts/`, as the
  [sprint README](README.md) describes.
- Write outputs only under ignored `artifacts/`, never `/tmp`. Author changes with an
  editing tool; English identifiers, Chinese comments.

### Needed from the user

| Item | Needed by | Status 4 Dec |
| --- | --- | --- |
| 2–4 participants with sessions booked for 14–17 Dec (D2) | Fri 11 Dec | Open |
| Protocol review (D13) | Fri 11 Dec | Held |
| Each participant's own device, recorded at the session (R27-F) | Sessions | Open |
| One Discord member for stage 2 (D4, D10), invited once the test page is published | After 11 Dec | Open |
| Whether to refresh the `master` handover after the sprint (R27-E, D8) | Fri 18 Dec | Open |

### Kickoff task list · from Monday 7 December

| Day | Task | Done when |
| --- | --- | --- |
| Mon 7 | **K0 · Workspace.** Fetch `chore-sow-delivery-plan`, check it out, `npm ci`, read the [agent checkpoint](../../docs/agent-checkpoint.md), repeat the readiness check above | Results match the readiness table |
| Mon 7 | **K1 · Content (R27-B/C).** In `src/content/perspectives.js`: start the chapter on `mitsui-rhythm`; replace the three remarks with A, AR-2 and D-1 (final EN/ZH); rewrite invitation and fact lines to match; update source lists (AIJ 1998 request, Kyoto City machiya booklet, building managers' pages, OSM); author label "Written by an AI guide" / "由 AI 导览撰写"; reveal button "Read the guide's note" / "读读导览的话" | Unit and browser checks updated; EN/ZH copy reviewed against the remark drafts |
| Mon 7 – Tue 8 | **K2 · First-view trial (R27-D).** One lossless reduction against the complete ledger, time-boxed to two days | Gate passed losslessly, or one lossy candidate with before/after views and the byte ledger, prepared for the user's review (D3) |
| Tue 8 | **K3 · Offer to continue (D14).** Single-moment start; neutral "Two more moments nearby" offer; `continue=0`; continuation fields in the trial record and the feedback export, compatible with existing saved records | Browser checks: offer appears once, both answers recorded, `continue=0` hides it, returning participant keeps the record |
| Tue 8 → Thu 10 | **W1 · Agent walkthrough, round 1** (see below), on the build with K1 and K3. Re-run 10 Dec with three personas, one at a time (D22) | Three persona reports; findings triaged into must-fix / should-fix / note |
| Wed 9 → Thu 10 | **K4 · Photo arm (R27-C).** A reproducible, tracked tool that produces perspective views from `rank-70` and `c76c8058` at the chosen viewpoints, replacing the synthetic "illustrated view" images, with "Photograph · Irvin Chen / Panoramax Taiwan · CC BY-SA 4.0" attribution | Tool README; output hashes; the three views checked against the remarks |
| Wed 9 → Thu 10 | **K5 · 3D arm (R27-B, D7, D18).** Fixed cameras at the photo viewpoints for all three moments (see the registration risk above); the captured surface as the "look closer" moment for remark A | Browser checks; one recorded frame per shared look |
| Thu 10 → Fri 11 | **K6 · Full verification.** Perspective suite in EN/ZH on desktop and phone layouts; surface race checks; gates; verifier. Create `experience/evidence/realism-01/value-test-sessions/` with its README and note template; the README states that raw notes stay private (D13a) | All pass |
| Fri 11 | **W2 · Round 2, trimmed (D23):** re-check each must-fix finding from round 1 on the complete build | No open must-fix finding |
| Fri 11 | **K7 · Publish.** Go/no-go includes the protocol's release-gate checks G1–G8 (D13c). Package (lossless model, D3), publish to Pages, verify every served byte and the ordinary HTTPS journey, update the checkpoint, send the user the participant links | Hosted checks pass; G1–G8 each verified or reported |
| 14–17 Dec | Sessions (user's participants, moderated by the user in English; protocol as approved) | Private notes `p1.md`…`p4.md`, outside the repository |
| Fri 18 | Synthesis and R28 recommendation; fold the market review into the competitor board (R27-E) | Synthesis page committed |

Publishing (K7) waits until K1–K6 pass, no must-fix walkthrough finding is open, and
each of the protocol's release-gate checks G1–G8 is verified or reported to the user.
The user rejected the lossy candidate (D3), so K7 ships the lossless model.

**What happened (14 Dec):** the scheduled sessions for 10–11 Dec never ran, so K4 and K5
were not built and Fri 11 passed without publishing. On 14 Dec, in a live session:
- the three round-1 must-fixes were fixed;
- W2 re-checked them with a full session walkthrough;
- the session folder for K6 was created.

At the user's approval (D25) the test page was then published as a pilot
(`e185fa5`). G1, G5 and G9 are verified on the published site. G2 and G3 are not met; that
was reported to the user. The test page's release did not touch the rest of the site.

### Agent walkthrough pilot (added 7 December at the user's request)

Before real participants arrive, **independent AI agents walk through the test as
simulated participants** with different travel-planning experience. The aim is to
catch common product-design and protocol mistakes early: unclear wording,
confusing controls, a broken flow, a script step that doesn't work. **It is not
evidence of human enjoyment or of the 3D-vs-photo question**, so its findings are
kept apart from session results and never counted in the R27 synthesis.

| Persona | Travel-planning experience | Language · device | First arm (round 1 / round 2) |
| --- | --- | --- | --- |
| W-A | First trip abroad; plans everything ahead with maps and blogs; never been to Japan | EN · desktop | walk / story |
| W-B | Has visited Kyoto many times; plans own walks; sceptical of AI-written content | EN · laptop trackpad | story / walk |
| W-C | Armchair traveller in mainland China; not travelling to Japan now; finds places through social feeds | ZH · phone | walk / story |
| W-D | Taiwan-based; reads Traditional Chinese natively; books trips quickly through booking apps | ZH · phone | story / walk |
| W-E | Careful planner with little 3D or game experience; prefers a fixed itinerary | EN · desktop mouse | walk / story |

| Rule | Detail |
| --- | --- |
| Independence | One fresh agent per persona per round. Each sees only the participant-facing consent lines and instructions from the [protocol](value-test-protocol.md), its persona and a local copy of the built page. It must not read design notes, plans, remark drafts or hypotheses. |
| Method | Each agent drives the page in a real browser at its persona's language and viewport, follows the session script as the participant, and keeps a think-aloud log with screenshots. At the end it steps out of the persona and lists defects in the page and in the moderator script. |
| Report | Per persona: think-aloud timeline; where it got stuck or confused; its offer decision and why; what it recalls about the Mitsui corner; friction per arm; wording problems in its language; accessibility problems; protocol problems. |
| Triage | The delivery lead classifies every finding as must-fix (blocks K7), should-fix or note, and records what was done. |
| Records | `experience/evidence/realism-01/agent-walkthrough/` with a README stating that these are simulated walkthroughs, not participant data. |
| Limits | Agents share a model family and can't represent real people's taste, fatigue or emotion; agreement among them is not validation. A finding is a hypothesis about a defect, confirmed by reproducing it. |

**What happened in round 1 (9 Dec):** five agents ran in parallel and all five hit the
subscription's 5-hour usage limit before writing their reports. They left 45–116
screenshots and logs each, but no reports. The parallel run also used up the window,
so the day-3 start arrived about 15 hours late.

**Re-run (10 Dec, D22):** W-A finished first, using 15 screenshots. It reported 17 defects
(2 suggested must-fix) and 7 moderator-script problems. Its report is in the
[agent walkthrough records](../../evidence/realism-01/agent-walkthrough/README.md).
W-B followed: 26 defects (2 suggested must-fix, one of them the same as W-A's) and 5
script problems. W-C hit the usage limit before the 05:30 UTC reset and was resumed at
06:25 UTC and finished with 20 defects (none suggested must-fix; touch control of the 3D
view is must-fix if it fails on a real phone) and 6 script problems. All three reports
are in; triage starts in the Thursday 09:00 session. The script problems led to D24.

### Operating within the 5-hour usage window (decided 10 December, D20–D23)

| # | Decision | Rule |
| --- | --- | --- |
| D20 | Fresh session for each daily start | Each scheduled start opens a new session that rebuilds the workspace (K0) and reads this plan and the agent checkpoint. Every decision is recorded here, so no chat context is needed. Progress is reported in the checkpoint, because the app task list belongs to the planning conversation. |
| D21 | Resume start about 5 hours later | A second start at about 14:05 UTC on each working day finishes only what the checkpoint shows as unfinished, and stops if nothing is left. |
| D22 | Round 1 re-run with 3 personas, one at a time | W-A (first trip abroad), W-B (Kyoto repeat visitor) and W-C (Chinese, phone), run sequentially. At most 15 screenshots each. Each agent writes its report incrementally from the start, so a cut-off still leaves a report. W-D and W-E are dropped from round 1. |
| D23 | Keep Fri 11 publishing, trim scope | Thu 10: round-1 reports and triage, must-fixes, K4, K5. Fri 11: K6, re-checking must-fix findings (round 2 shrinks to this), K7. |

Working rules within a window:
- Run long jobs in the background with one-line summaries.
- Read files in parts.
- View images only when a decision depends on them.
- Never run more than one subagent at a time.
- Commit, push and update the checkpoint after every task.
- Subagents may not write report files. The main session saves a subagent's returned
  report unchanged, with a provenance note (user approval, 10 Dec).

### Delivery risk watch (from 10 December, at the user's request)

Every scheduled session updates the **Status** column at its end and starts its status
message to the user with any risk marked **red**. A check-in at the end of each working
day reads the repository, compares progress with this plan and reports to the user (see
the agent checkpoint for the schedule). A red status needs a decision from the user, so
the session reports it rather than working around it.

**14 December:** none of the six scheduled sessions for 10–11 December ran. The server
stopped each one before it started, because the run needed usage credits on the user's plan,
and then turned it off. The evening check-ins were stopped the same way, so no warning went
out. Nothing was built between 10 Dec 06:36 UTC and 14 Dec; Fri 11 publishing was missed.
Until credits are enabled, this table is updated in live sessions.

| # | Risk to Fri 11 publishing and the 14–17 Dec sessions | Signal | Action if it turns red | Status 14 Dec 05:00 UTC |
| --- | --- | --- | --- | --- |
| RW1 | Thursday overload: triage of about 63 findings, the must-fixes, K4 and K5 in one day | K4 not committed by the end of the 14:05 session, or K5 not started | Report to the user with two options: publish Fri 11 with the K5 part finished so far, or publish by Mon 14 morning before the first session | **Red:** no work ran on Thu 10 or Fri 11; K4 and K5 not built. The user chose a pilot instead (D25): must-fixes fixed, walkthrough passed, pilot published 14 Dec |
| RW2 | K5 cannot frame the photo's corner in 3D (registration, §7) | Remaining offset too large for the recall question to fit both arms (G3) | Report G3 as unresolved at the K7 go/no-go, with the offset | Open: K5 not started; G2 and G3 not met, so the 3D-versus-photo comparison cannot run yet |
| RW3 | A must-fix stays open | W2 re-check fails on Fri 11 | K7 does not publish; report which finding and what blocks it | Green: all three fixed and re-checked locally on 14 Dec ([session walkthrough](../../evidence/realism-01/session-walkthrough/README.md)) |
| RW4 | Usage window cuts a session short | A session ends without a checkpoint entry or push | The next start resumes from the checkpoint; never run agents in parallel | Amber: W-C hit the limit once on 10 Dec |
| RW5 | A scheduled start arrives late (day 3 came 15.5 h late) | No new commit on the branch by about 11:00 UTC on a working day | The evening check-in tells the user; the next start picks up | **Red:** scheduled runs need usage credits on the plan; work moves to live sessions until credits are enabled |
| RW6 | Phone touch in the 3D arm (W-C D1) is unconfirmed on real hardware | Only an emulated phone with software rendering was tested | Ask the user, or a participant before their session, to try the published link on a real phone; if touch fails, phone participants get the story arm first | Green: on 14 Dec the user confirmed that touch works on their own phone on the published pilot (`68cc9e7`) |
| RW7 | Participants not booked | Fewer than 2 booked by Fri 11 | Remind the user in the Fri 11 check-in; sessions run with whoever is available (§7) | Open: the user is bringing Discord members in on Tue 15 Dec |
| RW8 | Hosted site differs from the local build | A G1 or G5 hosted check fails after publishing | Do not send the links; fix and re-publish | Green: pilot published 14 Dec as `e185fa5`, then updated as `68cc9e7` (scrolling and counter), each with the user's yes. Latest hosted checks: 20/20 files, 8/8 participant links, walkthrough 79/79 on the live site |
