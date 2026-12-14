# R27 value-test session protocol

2 December 2026 · **Approved by the user on 10 December 2026 (D13)**, with three
decisions: raw notes stay private and only the synthesis is public (D13a); the user
moderates every session in English (D13b); and items not yet verified stay open as
checks at the release gate (D13c, see the end of this file). On 10 December the user
also approved revising the session script after the simulated walkthroughs (D24); the
revised steps are marked "revised 10 Dec". Sessions run 14–17 Dec.

**Pilot from 15 December (D25).** The published build `e185fa5` has no photo version
(K4) and no photo-matched 3D cameras (K5). Its "Map & story" arm shows an illustration
labelled "not a photograph", so where this protocol says "photo" or "matched photo/story
version", the pilot has an illustrated story version instead. The pilot shows how people
use the page, the offer, recall and friction; it does not answer the 3D-versus-photo
question. Release-gate checks G2 and G3 are not met and were reported to the user.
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
| Consent | Before starting, read the consent lines below and record two answers: consent to the session, and separately whether short quotes may appear in the public summary. Notes describe actions and quotes; **no audio, video or screen recording** unless the participant separately agrees, and even then it stays outside the repository. |
| Moderator and language (D13b) | The user moderates every session **in English**. Participants who use the Chinese interface hear the English prompts and may answer in either language; note the language of each answer. |

Consent lines to read aloud:

> "This is a test of a website, not of you. There are no wrong answers and you can
> stop at any time. I'll take written notes on what you do and say, under a code
> like P1, without your name. Anything you type stays in this browser unless you
> choose to share it. Is that OK?"
>
> "Afterwards we write a short public summary. May I quote a sentence or two of what
> you say, without your name? It's fine to say no."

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
| 0 · Copy check | Done in K1: the reveal button reads **"Read the guide's note"** (读读导览的话) and the author label **"Written by an AI guide"** (由 AI 导览撰写). Before the first session, confirm both on the published site. | — |
| 1 · Intro (2 min) | Consent lines. "Explore this the way you would if a friend sent you the link. Think aloud if you like. Stop whenever you would normally stop." Do **not** say which version is new or preferred. | — |
| 2 · First arm, free (≤15 min) | Silence. Help **only** if they are stuck for 60 s. *Revised 10 Dec:* the first hint is "What would you try next?"; only if they are still stuck 60 s later, name the control they need. Record every hint with its time. Do **not** ask them to save or write. When the page offers "Two more moments nearby", **say nothing**; if asked, answer "Whatever you'd normally do." | Time to first meaningful action; whether they reveal remark A; what they look at; spontaneous "keep this view" or notes; **the offer: Continue or Finish here, at what time, any reason spoken, which moments they then view**; load or control failures (kept separate from loss of interest); quotes |
| 3 · Recall (2 min) | *Revised 10 Dec:* ask them to look away from the screen, or put the phone face down. Open first: "What do you remember noticing?" "Did anything make you want to look again?" Then specific: "What do you remember about the building at the first stop?" | Concrete details named, first unprompted, then for the Mitsui corner (window grid, curved columns), to see whether attention on remark A holds when it was one of three |
| 4 · Reflection (1 min) | *Revised 10 Dec:* they may look at the page again. Point to the optional in-page reflection; they may skip. If it isn't showing because they stopped before the end, ask them to press **Finish for now** (先到这里) at the bottom of the page, which opens it. | Enjoyment 1–5 and their reason, exactly as given |
| 5 · Second arm (≤8 min) | *Revised 10 Dec:* "Here is a second, shorter way to see the first stop." Open the other arm with `continue=0` in the same browser: the first moment only, no offer. The page keeps the first arm's state, so the guide's note may already be open; record that and don't explain it. | Same observations, marked "second arm" |
| 6 · Comparison (3 min) | *Revised 10 Dec:* "If you came back tomorrow, which would you choose: Walk & look, Map & story, or neither? Why?" "What got in the way in each?" | Preference and reasons; friction per arm |
| 7 · Close (1 min) | *Revised 10 Dec:* thank them. Ask whether they are willing to press **Download my feedback** (下载我的反馈) and send you the file; it's fine to say no. Optional: "If a friend were about to open this link, what one sentence would you tell them?" (spoken; counts as **instructed**, kept apart from spontaneous saving) | Feedback file: sent or declined |

The revisions come from the simulated walkthroughs W-A and W-B
([agent walkthrough records](../../evidence/realism-01/agent-walkthrough/README.md)):
- the old recall question, "the corner building across the crossing", fitted two stops;
- the recall step said not to reopen the page, but the reflection step pointed to it;
- "the same place" promised more than the one-stop second arm shows;
- "choose to continue" assumed an answer;
- "a sentence for the next visitor" described a feature the page doesn't have;
- the consent lines didn't say the moderator would ask for the feedback file.

**Button names for the moderator (added 10 Dec, from W-C).** The moderator speaks
English while some participants see the Chinese interface. Use these names, taken from
the page's own labels:

| English | 中文 | What it does |
| --- | --- | --- |
| Walk & look / Map & story | 边走边看 / 地图与故事 | The two arms (mode toggle on the landing page) |
| Begin this little journey | 开始这段小小的旅程 | Starts the first moment |
| Walk to this viewpoint · Look here · Reset view | 走到这个观察点 · 看向这里 · 重置视角 | 3D arm camera controls |
| Read the guide's note | 读读导览的话 | Reveals the AI guide's note |
| Keep this view · Save this moment | 留下这个视角 · 保存这一刻 | Keeps a framing; saves it with a note |
| Keep exploring · Finish this little walk | 继续探索 · 结束这段漫步 | Moves on; at the last moment, opens the reflection |
| Two more moments nearby: Continue / Finish here | 附近还有两个视角：继续看看 / 到此结束 | The offer after the first moment |
| Finish for now | 先到这里 | Opens the reflection at any time |
| Download my feedback | 下载我的反馈 | Saves the feedback file |
| Begin again | 重新开始 | Clears this device's walk, after a confirmation |

If the 3D arm fails to load or becomes unusable, record it, offer the page's own
**Continue with map & story** (继续浏览地图与故事), and keep observing. That is a load failure, not a
preference.

## Records

**Privacy (D13a).** The repository is public, so participants' raw notes are **never
committed**. The moderator keeps one private note file per participant (`p<N>.md`)
outside the repository, in the moderator's own private storage. The repository's
`experience/evidence/realism-01/value-test-sessions/` holds only:
- its README;
- this template;
- the synthesis, which uses P-codes and quotes only participants who agreed to be quoted.

Template for the private note files:

```markdown
# P<N> · <date> · <EN|ZH> · first arm <walk|story>
Background: Kyoto <…> · 3D games <…> · relationship to author <…>
Device: <model> · <OS> · <browser + version> · <input> · <connection>
Remark shown: <remark A, stage-1 AI | stage-2 contributor> · continuation remarks: <01 id, 03 id>
Consent: yes, notes only · public quotes: <yes | no>
Answer language: <EN | ZH | mixed>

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
Would choose: <walk|story|either|neither> · Because: "<…>"
Friction 3D: <…> · Friction story: <…>

## Close
Feedback file: <sent | declined> · Sentence for a friend: "<…>"
```

The page's **Download my feedback** (下载我的反馈) file, where the participant agrees, is kept
privately as `p<N>-feedback.json` beside the private note. It holds the trial record
(including the continuation offer and response) and a separate 1–5 score and reason for
each version the participant rated (since 14 Dec, G9), not notes or camera positions. The synthesis may cite counts from these files; the files themselves stay
private. The repository folder's README lists its own files with byte counts and
SHA-256, as for other evidence.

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

## Release-gate checks still open (D13c)

The user approved this protocol with every line that is not yet verified left open,
to be checked at the K7 go/no-go on Friday 11 December. K7 does not publish while any
line below is unresolved; each is either verified, with evidence, or reported to the
user with its effect on the sessions.

| # | Protocol line that depends on it | Check at the release gate | Status 14 Dec (pilot release `e185fa5`) |
| --- | --- | --- | --- |
| G1 | First-arm links `?mode=walk` / `?mode=story`, second-arm links `continue=0` | Open each link on the **published** site in EN and ZH; the second arm shows one moment, no offer, and keeps the first answer | Verified on the published site: 8/8 links serve the new page, and the walkthrough checks one moment and no offer in the second arm ([release record](../../evidence/realism-01/perspective-release/README.md)) |
| G2 | "A second, shorter way to see the first stop": the photo version shows the real place | The story arm shows the licensed Panoramax photographs with attribution, not the synthetic illustration (K4) | **Not met; reported to the user**, who approved the pilot without it (D25) |
| G3 | The 3D arm's shared look and the recall question "the building at the first stop" | The 3D arm frames the same corner as the photograph (K5), so the recall question fits both arms | **Not met; reported to the user** (D25). The recall question still names the first stop unambiguously |
| G4 | Step 0 copy check | Labels name the AI guide in both languages | Verified (K1 content test) |
| G5 | "Begin again" or a fresh private window between participants | On the published site, "Begin again" clears notes, trial record and the continuation answer | Verified on the published site (walkthrough, three setups) |
| G6 | "Download my feedback" | The export works on a real phone and a real desktop browser, and includes the continuation fields | Browser suite only; real-device check pending |
| G7 | ~35-minute session | The full script fits in about 35 minutes on an ordinary connection, in a timed dry run by the moderator or an agent walkthrough | Unverified |
| G8 | Moderator in English with Chinese-UI participants (D13b) | The English prompts make sense against the Chinese interface: the offer, the button names and the recall question | Button names match the glossary on the published site (14 Dec walkthrough); a person checking the prompts against the Chinese page is still pending |
| G9 | Step 5's second arm in the same browser (added 10 Dec) | The second arm's reflection starts empty, so each arm's score is its own (walkthrough finding W-B D2) | Fixed, and verified locally and on the published site, 14 Dec ([session walkthrough](../../evidence/realism-01/session-walkthrough/README.md)) |
