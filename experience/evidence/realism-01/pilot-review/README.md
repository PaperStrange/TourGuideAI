# Review of the R27 pilot after the user's criticism (14–15 December 2026)

On 14 December the user tried the published pilot (`68cc9e7`) and said it was "way too much
lackluster even worse than the point when this chat session is started", that review of
the agent's work is "badly needed", and asked for a look at competitors, map apps and
content platforms and at the recorded criticism, "to avoid the same stupidity". This folder
is that review. The lessons it produced are L14–L18 in
[lessons.md](../../../sprints/realism-01/lessons.md); read those first.

## How it was done

Five independent agents, each returning structured findings (the JSON files below):

| File | Who | Method |
| --- | --- | --- |
| `critic.json` | Product critic who did not read the repository | Looked at 16 screenshots: the live pilot, the 2 December version served locally, the two demos the user had approved, and the home page |
| `records.json` | Auditor | Checked the R27 delivery against lessons L01–L13, the 27 October feedback, decisions D01–D28 and the handover, with file and commit references |
| `ai-guides.json`, `map-apps.json`, `content-platforms.json` | Researchers | Web research on 14 AI guides and travel assistants, 14 map products and 12 content or activity platforms |

**Limits.** Two adversarial verification passes were planned and did not run: the user's
usage allowance was nearly spent. The delivery lead spot-checked the audit's headline numbers
against the repository; the 19 December check found two counts and two statements in
`records.json` that did not match. The research is mostly vendor pages, listings
and press; no agent operated the apps, and several Klook, KKday, Xiaohongshu, Mafengwo and
Dianping pages refused automated access (listed in each file's `could_not_access`).

**Corrected 17 December.** The verification passes later ran and confirmed the direction of
this review but corrected several points. In particular, the "before" page was the
19 October build; several criticised features were the delivery lead's recommendations that
the user approved; the approved look is a building in Canada; and the 93-hour gap includes an
unscheduled weekend. See the
[corrections](../decision-materials/README.md#corrections-to-the-15-december-review).

**Re-checked 19 December.** Every claim in this folder was re-opened at its source, with
quote, link and date; see the
[appendix of proofs](../decision-materials/README.md#appendix-of-proofs-19-december). Points
that change how this review reads:
- Several lines filed as the user's words are the agent's reports: the 27 October feedback
  (the same day's decision record gives it to the user's colleagues) and the 14 November
  "looks perfect" approval. The user's own words exist only from 2 December.
- Ctrl-to-zoom was made at the user's request, the single opening stop was the user's choice
  (D14), and the locked note and 1–5 form were already in the October build.
- The pilot's only route and next action is the footer link to a Maps page.

## Verdict

The user is right. "Lacklustre" is accurate. "Worse than at the start" is accurate for the
first impression and wrong only for the text of stops 2 and 3, which got better and was then
hidden.

1. **What is on screen is not a real place.** The pilot shows the grey block model of
   Shijō–Karasuma from several storeys up: no sky, people or signs. This is the scene the
   user rejected on 27 October ("rigid and unrealistic", L01). In two weeks nothing about how
   the place looks changed: of 14,106 inserted lines, 270 are product source, and none touch
   the scene, imagery or camera.
2. **The look the user approved is absent.** The captured building demo the user praised on
   14 November (D21) and the photo-based Kyoto surface from R20–R26 are not on the page or
   linked from it. The user's own R27 decision, the walk plus the captured-surface close-up
   (D7), was never built.
3. **The guide writes about a photograph the visitor may not see**, and the page says so.
4. **Reading replaced experience (L04).** Notes grew from about 15–20 words to 53–60. On a
   phone the 3D view is about a quarter of the screen and scrolls away when the note opens.
5. **The sprint made the page a test instrument.** One stop instead of three, with the two
   best notes behind an offer. A locked note with hints. A score form at the end. Ctrl to
   zoom. Eight link variants (L06).
6. **Process over product (L12).**
   - 19 of 29 commits are plans, protocols and records.
   - The first two days went to a size trial the user rejected.
   - Scheduled work silently did not run for 93 hours.
   - Release reports led with pass counts that say nothing about quality.
7. **The delivery lead's own research said this and was not followed.** The 2 December
   hands-on review called the scene "Grey boxes with repeated windows". The market research
   listed AI narration as a commodity and said to compete on a human guide's way of seeing.

## What users of other products expect

- **Map apps** pair an aerial model (where am I) with eye-level photographs (what will I
  see). Entry is one tap, names sit on the scene, a mini-map stays visible, and the preview
  ends in directions. Google and Apple already cover Kyoto, free.
- **AI guides and travel assistants** show the real place at once and tie what the guide
  says to what is in view, often as audio. They carry hours, prices and reviews, and end
  every answer in an action. The best-rated guides are human-written stories.
- **Content platforms** sell a place through a named person, an ordered route you could do
  today, one hook per stop, checkable numbers, an honest downside, and save, share or book.

Against that bar the pilot has no real imagery, no voice, no route, no practical facts, no
next action and nothing to share.

## Files

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `ai-guides.json` | 41,760 | `aeda23cf10204cf782c7f0552a07ef566f75215becdce1273ed212f7492fa71b` |
| `content-platforms.json` | 49,064 | `0d5d549ae0a3fdd8dce0817b72001b47f0658a931ae7e3696f2d6267c73174be` |
| `critic.json` | 16,847 | `0de3c9c8bc378a72dc5382bd53e72c4ce85b31cad8b88e247f9d5e6440460e23` |
| `map-apps.json` | 36,915 | `dcf6ea6df6bdcf34f3101df198505ff39c5c430a8e4157476a87ba6d09319f71` |
| `records.json` | 44,934 | `92ee6f4b33977b23f24964e0cf77d3687be70fee75274029e8c9b18d90e97ef3` |
