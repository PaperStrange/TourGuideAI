# Sprint R27 · draft for discussion

2 December 2026 · **Draft, not approved.** Prepared from the
[handover](../handOff/agent-handover.md), the `chore-sow-delivery-plan` backlog
(R01–R26) and the [December competitive landscape](competitive-landscape-2026-12.md).
Dates, owners and scope are proposals until the user decides the open points in §6.

## 1 · Proposed goal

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

## 3 · Work tracks

| ID | Track · owner | Deliverable | Exit evidence |
| --- | --- | --- | --- |
| R27-A | Product / QA | Formative test protocol and sessions: 5–8 people, ~30 min each, counterbalanced order of the two variants. Record device, Kyoto/game familiarity and relationship to the author. | Per-participant notes: freely chosen continuation, what they noticed, whether they framed/wrote something, load or control failures kept separate from loss of interest. No statistics claimed. |
| R27-B | Interface / content | **Variant 3D:** the published Kyoto surface demo plus one shared look (the author's camera position and a short remark), then "frame your own view + one optional sentence". Reuse `experience/src/perspective` patterns. | EN/ZH, desktop and phone layouts; automated browser checks; Pages bytes verified as in previous releases. |
| R27-C | Interface / content | **Variant story/photo:** the same Panoramax photographs, map position, author remark and the same "keep a view + sentence" action, presented as a well-made flat page. | Same checks as R27-B; matched text and sources, attribution CC BY-SA 4.0 retained. |
| R27-D | Asset / rendering | One time-boxed (2 days) lossless first-view reduction trial against the complete ledger, as the handover specifies. Failed trials listed in the handover are not repeated. | Gate passed with exact pixel/accessor equality, **or** a short options note for the user (see D3). |
| R27-E | Research / delivery | Fold this market review into `experience/sprints/realism-01/research/competitors.md`. Refresh the handover on `master` after the sprint. | Committed docs; handover byte readback as usual. |
| R27-F | Product | Two physical device profiles for R14, using phones that participants and the user already own. | Device model, OS and browser recorded per session. A first real-device observation of the demo. |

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
    Author remark and shared look     :b0, 2026-12-07, 2d
    Variant 3D                        :b1, 2026-12-08, 4d
    Variant story/photo               :c1, 2026-12-08, 3d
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
| D1 | Sprint focus | (a) value test + bounded perf; (b) continue the handover's engineering order (payload, then route); (c) pivot now to story-first | (a) |
| D2 | Participants | Who can join 5–8 sessions in 14–17 Dec, remote or in person | User's network, colleagues who did not see earlier builds |
| D3 | 4 MiB gate if the lossless trial does not close it | (i) accept a stated, reviewed lossy trade-off; (ii) count the initial photograph separately and document it; (iii) keep the gate open and move on | (iii) for this sprint; decide after R27-A |
| D4 | Author of the shared remark | The user or a colleague who knows the Shijō area (real contributor), or a clearly labeled team-authored example | Real contributor |
| D5 | Chinese script | Simplified only, or also Traditional (Taiwan/HK arrivals to Japan grew in 2026 while mainland arrivals fell ~56%) | Note for R28; no change in R27 |
| D6 | Sprint length and dates | 1 week or 2 weeks | 2 weeks, 7–18 Dec |

## 7 · Risks

| Risk | Mitigation |
| --- | --- |
| Too few participants | Run with whoever is available; report the count as is; no percentages |
| The 3D variant loses on load time rather than experience | Record load/control failures separately (protocol already requires this) |
| Story/photo variant is weaker by construction | Give it the same author, text, sources and keep/share action; use a polished layout |
| Free-source rights for the photos | Reuse the existing Panoramax CC BY-SA 4.0 sources and attribution records |
