# Agent walkthrough, round 1 re-run (10 December 2026)

These are reports from **simulated participants**: AI agents role-playing the personas in
the R27 plan ([value-test-increment.md](../../../sprints/realism-01/value-test-increment.md),
"Agent walkthrough pilot", D22). They are a rehearsal for finding design defects before real
people take part. They are not human data and are not counted in the value test.

## What was tested

- Build: `artifacts/realism-01/agent-walkthrough/site-r1`, built 9 December 04:30 UTC from
  `40cdb49` (K1 content and K3 offer to continue). K4 (photo version) and K5 (photo-matched
  3D cameras) were not built yet.
- Served locally at `http://127.0.0.1:4193/` with `python3 -I -m http.server`.
- Each agent ran alone with its own browser profile, at most 15 screenshots, and wrote its
  report as it went. It was told to judge only from the page and not to read the repository.
- The prompt is in [persona-prompt-template.md](persona-prompt-template.md).

| Persona | Experience | Language · device | Part 1 / part 2 | Status |
| --- | --- | --- | --- | --- |
| W-A | First trip abroad; plans with maps and blogs | EN · desktop 1440×900 | walk / story (`continue=0`) | Report below |
| W-B | Kyoto repeat visitor; sceptical of AI-written content | EN · laptop 1280×800, trackpad | story / walk (`continue=0`) | Report below |
| W-C | Armchair traveller in mainland China; social feeds | ZH · phone (Pixel 7) | walk / story (`continue=0`) | Report below |

The first attempt on 9 December ran five agents in parallel; all five hit the usage limit
before writing a report. Their partial files stay in `artifacts/realism-01/agent-walkthrough/r1/`.

## W-A results

W-A chose **Continue** at "Two more moments nearby" ("I plan everything"), gave the
reflection a 3, and said they would come back to Map & story. The report lists 17 defects
(2 must-fix, 12 should-fix, 3 notes) and 7 problems with the moderator's script.

The two suggested must-fix findings:

1. **D1:** "About this place" says "The photograph shows the window grid…" and credits a
   Panoramax photo, but only the 3D model is shown. Story mode labels the same view
   "Illustrated view · not a photograph" right next to that text.
2. **D2:** "Read the guide's note" stays disabled with no explanation. "Look here" and
   looking at the building did not unlock it; only "Walk to this viewpoint", below the map,
   did, after about 30 s of software rendering.

D7 (silent resume and a skipped stop 2) may come from the agent reopening the page at every
step, which it reported in section 9. Triage should check D7 with a scripted single visit.

## W-B results

W-B chose **Continue** at the offer ("one hedged note is not enough to judge"), gave the
reflection a 3, and said they would come back to Map & story. The report lists 26 defects
(2 must-fix, 10 should-fix, 14 notes) and 5 problems with the moderator's script.

W-B's attempt to write its report file was refused by the permission check (W-A's was
not), so it returned the report in its final message. The planning session saved that text
unchanged in `w-b-report.md` at the user's request, with a provenance note at the top.

The two suggested must-fix findings:

1. **D1:** the same "The photograph shows…" contradiction that W-A reported (W-A's D1).
2. **D2 (study):** the part-2 reflection opens pre-filled with the part-1 score and
   sentence, because both parts share browser storage. Feedback on the two arms mixes.

Both agents also reported, independently:
- "01 / 01" hiding the other two stops;
- the scroll wheel zooming the 3D view in walk mode;
- notes that never say whether the columns are original;
- a map without Karasuma or a north arrow, and "Daiya" left unexplained;
- the ambiguous corner-building recall question;
- a part 2 that is not comparable with part 1.

## W-C results

W-C hit the usage limit after 4 screenshots and was resumed after the 05:30 UTC reset.
Its report write was refused in the same way as W-B's, and the returned text is saved
unchanged in `w-c-report.md`.

W-C stopped after the first moment ("save it and move on, like a good feed post"): its
script pressed **Finish for now** (先到这里) rather than either offer button. It gave the
reflection a 4 and said it would come back to Map & story, because the sliders let it zoom
into the columns. The report lists 20 defects (11 should-fix, 9 notes) and 6 script
problems. (14 Dec: D1 did not reproduce. The user confirmed touch works on their own phone
on the published pilot.) None is suggested must-fix, but its D1 becomes must-fix if it reproduces on a
real phone: touch drag, tapping the road and "Walk to this viewpoint" gave no visible
change on the emulated phone.

Its findings that the other two did not report:
- romanised and English labels on the Chinese page (MITSUI, DAIYA, SHIJŌ–KARASUMA);
- Chinese wording that reads as translated (for example 「0/500 字符」, 「你有多享受这段体验？」);
- touch targets as small as 20 px;
- letter-spacing meant for English capitals applied to Chinese;
- a share link unsuited to WeChat.

For the English-speaking moderator it asked for a glossary of the Chinese button names,
now in the protocol (D24).

Agreement between agents shares a model family and is not validation. Each finding is
reproduced before it is fixed.

**14 December:** the three must-fix findings were fixed and re-checked on a local build:
- the "photograph" text (W-A D1, W-B D1);
- the pre-filled second reflection (W-B D2);
- the grey note button (W-A D2, D3).

See the [session walkthrough](../session-walkthrough/README.md).

Two should-fix findings were then fixed at the user's request and published to the pilot
(`68cc9e7`, [release record](../perspective-release/README.md)):
- scrolling over the 3D view now moves the page (W-A D4, W-B D5);
- the counter shows "01" until the offer is accepted (W-A D5, W-B D3, W-C D8).

The other should-fix findings and notes are not yet triaged one by one.

## Files

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `w-a-report.md` | 30,485 | `d38c9b6d923bd6eeaa69f6ef3bccfaec1728b7542a016b2c818f323c9f60dadf` |
| `w-a-p1-02-after-begin.png` | 666,350 | `ed675f54ab5997c04275b1a41db2c6283114767846d96e6e358cc8b17dd4ac42` |
| `w-a-p1-08-about-this-place.png` | 471,241 | `e7a1f7fce578e0d4abca2b81cc15b3282fe2039bff7694676d2e2299352ca53b` |
| `w-a-p2-03-story-sliders.png` | 569,827 | `72e0414610b8e58a40a230474f843670db35c49c929c5c94db8c6acb1340f585` |
| `w-b-report.md` | 16,487 | `45cb71b27bf71e605b3cbf3ef3c49826ce7aec7fe7bf30c6aa16afb4353722e3` |
| `w-b-p1-04-guide-note.png` | 406,772 | `a0bca7357c964851318271ba565d3f84ffb451615657fb959b4e7528855ed576` |
| `w-b-p2-04-walk-finished.png` | 70,279 | `e0f60c28da2a5c05a2ca22e86cdc12d349c28555fb75d98c4faab7cf9e0e33bf` |
| `w-c-report.md` | 15,032 | `cf11b33887edba63e5a8a167781bde96371a1b9763589ba901a60609826352a7` |
| `w-c-p1-01-landing.png` | 703,527 | `90ec989885b28923a23659afb286c335fc0c68fb6bca55255d3015f455157a9e` |
| `w-c-p1-05-after-save.png` | 176,985 | `bece7c50e977b131b4b714000a4c17c68ee680a9539a26e92ebf3ece7d797e79` |

W-A's three screenshots show its D2 (disabled note button), D1 (the photograph wording) and
D1/D14 (the "not a photograph" label and the story sliders). W-B's two show its D6 (a "pale"
note beside a dark model) and D2 (the pre-filled part-2 reflection). W-C's two show its D3
and D4 (romanised labels on the Chinese landing page) and D8 (competing controls after
saving). The other screenshots, logs and step scripts stay in the ignored folders
`artifacts/realism-01/agent-walkthrough/r1-rerun/W-A/`, `…/W-B/` and `…/W-C/`, which exist
only in this container.
