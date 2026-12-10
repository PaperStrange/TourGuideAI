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
| W-B | Kyoto repeat visitor; sceptical of AI-written content | EN · laptop 1280×800, trackpad | story / walk (`continue=0`) | Running |
| W-C | Armchair traveller in mainland China; social feeds | ZH · phone | walk / story (`continue=0`) | Next |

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

Triage into must-fix / should-fix / note is still to do (Thursday 10 December session).

## Files

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `w-a-report.md` | 30,485 | `d38c9b6d923bd6eeaa69f6ef3bccfaec1728b7542a016b2c818f323c9f60dadf` |
| `w-a-p1-02-after-begin.png` | 666,350 | `ed675f54ab5997c04275b1a41db2c6283114767846d96e6e358cc8b17dd4ac42` |
| `w-a-p1-08-about-this-place.png` | 471,241 | `e7a1f7fce578e0d4abca2b81cc15b3282fe2039bff7694676d2e2299352ca53b` |
| `w-a-p2-03-story-sliders.png` | 569,827 | `72e0414610b8e58a40a230474f843670db35c49c929c5c94db8c6acb1340f585` |

The three screenshots show D2 (disabled note button), D1 (the photograph wording) and D1/D14
(the "not a photograph" label and the story sliders). W-A's other 12 screenshots and its step
scripts stay in the ignored folder `artifacts/realism-01/agent-walkthrough/r1-rerun/W-A/`,
which exists only in this container.
