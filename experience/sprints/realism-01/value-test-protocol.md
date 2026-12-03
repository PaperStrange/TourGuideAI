# R27 value-test session protocol

2 December 2026 · Draft for the user's review before sessions start (14–17 Dec).
Owner: product / QA. Part of the [R27 value-test increment](value-test-increment.md),
item R27-A.

## What this test can and cannot show

It is a **formative** round: 2–4 people, one moderated session each, on
`perspective.html`. It looks for signs that participating in the place in live 3D
adds enjoyment or noticing beyond a matched photo/story version, and for the
friction that gets in the way. It reports each person's observations as they
happened. It reports **no percentages, rates or significance**, and it is not
[Benchmark V1](benchmark.md), which needs 32 fresh participants per product. The
result feeds the R28 decision in §5 of the increment.

## Participants

| Rule | Detail |
| --- | --- |
| Who | 2–4 people who have not seen earlier TourGuideAI builds and did not write the remark. Discord community members may take part. |
| Identity | Pseudonymous IDs **P1–P4** only. No names, contacts or faces in the repository. |
| Background recorded | Been to Kyoto (never / once / more); plays 3D games (rarely / sometimes / often); preferred language (EN / ZH); relationship to the remark's author (none for the AI remark; for the stage-2 contributor: stranger / acquaintance / friend). |
| Device recorded | Device model, OS, browser and version, input (mouse / touch / trackpad), connection (Wi-Fi / mobile). These also serve R27-F. |
| Consent | Before starting, read the consent lines below and record a yes. Notes describe actions and quotes; **no audio, video or screen recording** unless the participant separately agrees, and even then it stays outside the repository. |

Consent lines to read aloud:

> "This is a test of a website, not of you. There are no wrong answers and you can
> stop at any time. I'll take written notes on what you do and say, under a code
> like P1, without your name. Anything you type stays in this browser unless you
> choose to share it. Is that OK?"

## Assignment and order

Each participant uses **both arms**, in counterbalanced order:

| Participant | First arm | Second arm |
| --- | --- | --- |
| P1 | Walk & look (3D) | Map & story (photo) |
| P2 | Map & story | Walk & look |
| P3 | Walk & look | Map & story |
| P4 | Map & story | Walk & look |

The **first arm is the primary observation**: the story is new to the participant
only once. The second arm gives only a comparison and a preference; it cannot show
independent noticing or recall. Open the first arm with its link (`?mode=walk` or
`?mode=story`). The page records the link as the assignment source and any switch
as a crossover; that behaviour was fixed and verified before the sprint (see the
[pre-sprint code review](../../evidence/realism-01/pre-sprint-code-review/README.md)).

## Before each session (moderator checklist)

- [ ] Use a **fresh private window**, or press **Begin again** (重新开始) on the page, so the
      participant does not inherit the previous person's notes and trial record.
- [ ] Open `perspective.html?lang=<en|zh>&mode=<first arm>` from the published site;
      confirm it loads to the landing page.
- [ ] Note which remark version is live (stage-1 AI remark or stage-2 contributor).
- [ ] Have the per-participant note template (below) open.
- [ ] Remote sessions: the participant shares their screen; the moderator does not
      control their pointer.

## Session script (~35 minutes)

The first arm starts with **one moment** (remark A, the Mitsui corner) and then
offers two more (decision D14; see "Structure contrast" in the
[increment](value-test-increment.md)). The second arm shows the single moment only.

| Step | Moderator says / does | Observe |
| --- | --- | --- |
| 0 · Copy check | Before the first session: the reveal button currently reads **"Read the studio's thought"** (读读团队的感想). With a remark labeled "Written by an AI guide" that wording is untrue; R27-B/C must change it (for example "Read the guide's note" / 读读导览的话) and the "Studio sample" author label to match the remark's real author. | — |
| 1 · Intro (2 min) | Consent lines. "Explore this the way you would if a friend sent you the link. Think aloud if you like. Stop whenever you would normally stop." Do **not** say which version is new or preferred. | — |
| 2 · First arm, free (≤15 min) | Silence. Help **only** if they are stuck for 60 s, and record every hint. Do **not** ask them to save or write. When the page offers "Two more moments nearby", **say nothing**; if asked, answer "Whatever you'd normally do." | Time to first meaningful action; whether they reveal remark A; what they look at; spontaneous "keep this view" or notes; **the offer: Continue or Finish here, at what time, any reason spoken, which moments they then view**; load or control failures (kept separate from loss of interest); quotes |
| 3 · Recall (2 min) | Open first: "What do you remember noticing?" "Did anything make you want to look again?" Then specific: "What do you remember about the corner building across the crossing?" | Concrete details named, first unprompted, then for the Mitsui corner (window grid, curved columns), to see whether attention on remark A holds when it was one of three |
| 4 · Reflection (1 min) | Point to the optional in-page reflection; they may skip. | Enjoyment 1–5 and their reason, exactly as given |
| 5 · Second arm (≤8 min) | "Here is another way to see the same place." Open the other arm with `continue=0`: the single moment only, no offer. | Same observations, marked "second arm" |
| 6 · Comparison (3 min) | "If you came back tomorrow, which way would you choose to continue, and why?" "What got in the way in each?" | Preference and reasons; friction per arm |
| 7 · Close (1 min) | Thank them. Optional: "Would you leave a sentence for the next visitor?" (counts as **instructed**, kept apart from spontaneous saving) | — |

If the 3D arm fails to load or becomes unusable, record it, offer the page's own
**Continue with map & story** (继续浏览地图与故事), and keep observing. That is a load failure, not a
preference.

## Records

Per participant, a note file `p<N>.md` in
`experience/evidence/realism-01/value-test-sessions/` with this template:

```markdown
# P<N> · <date> · <EN|ZH> · first arm <walk|story>
Background: Kyoto <…> · 3D games <…> · relationship to author <…>
Device: <model> · <OS> · <browser + version> · <input> · <connection>
Remark shown: <remark A, stage-1 AI | stage-2 contributor> · continuation remarks: <01 id, 03 id>
Consent: yes, notes only

## First arm
- First meaningful action at <m:ss>: <…>
- Revealed remark A: <yes/no, when>
- Offer "Two more moments nearby": <Continue | Finish here> at <m:ss> · reason spoken: "<…>"
- If continued: moments viewed <01 / 03> · remarks revealed <…> · stopped at <m:ss>, because "<…>"
- Spontaneous view kept / note written: <…>
- Hints given: <none | time + words>
- Failures (load/controls): <…>
- Quotes: "<…>"

## Recall
Open: <what they named unprompted>
Mitsui corner: <details named: window grid / curved columns / other / nothing>

## Reflection
Enjoyment: <1–5 | skipped> · Reason: "<…>"

## Second arm
<same fields, shorter>

## Comparison
Would continue with: <walk|story|either|neither> · Because: "<…>"
Friction 3D: <…> · Friction story: <…>
```

The page's **Download my feedback** (下载我的反馈) file, where the participant agrees, is saved as
`p<N>-feedback.json` beside the note. It holds the trial record (including the
continuation offer and response) and the 1–5 score, not notes or camera positions.
The export passes in the browser suite; confirm it once on a real device before
the first session. The folder README lists
every file with its byte count and SHA-256, as for other evidence.

## Synthesis (18 Dec)

One page in the same folder: each participant's story in a few lines; friction per
arm; whether any participant showed added noticing or enjoyment **in their first
arm** that the other arm's first-arm participants did not; and how that maps onto
the three outcomes in §5 of the increment. With two to four people, the honest
result may be "mixed"; say so.

Report the structure contrast separately, per person: who continued after remark A
and why, who stopped and why, and whether those who continued still named the
Mitsui corner's details. Write it as counts with reasons ("3 of 4 continued: …"),
never as a rate. This shows whether people want more after one borrowed look. It
does not show that three moments are better than one: the sequence is always seen
second.
