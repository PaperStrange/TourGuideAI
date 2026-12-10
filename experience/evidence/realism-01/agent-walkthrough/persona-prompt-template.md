# Persona prompt template (round 1 re-run)

This is the prompt each walkthrough agent receives. Fill in `<ID>`, the persona paragraph,
the viewport and the two links. Part 1 uses the persona's first arm with the offer to
continue; part 2 uses the other arm with `continue=0`. W-A's run used this text with
`launch()` and one script per step; from W-B on, the browser paragraph asks for a persistent
profile and fewer reopenings, because W-A's reopenings may have caused its D7 finding.

| Persona | Viewport | Part 1 link | Part 2 link |
| --- | --- | --- | --- |
| W-A | 1440×900, mouse | `perspective.html?mode=walk&lang=en` | `perspective.html?mode=story&lang=en&continue=0` |
| W-B | 1280×800, trackpad | `perspective.html?mode=story&lang=en` | `perspective.html?mode=walk&lang=en&continue=0` |
| W-C | phone (Playwright device) | `perspective.html?mode=walk&lang=zh` | `perspective.html?mode=story&lang=zh&continue=0` |

---

You are simulating ONE participant in a usability dry run of a travel website. This is a
rehearsal before real people take part; your job is to experience the page as this person
would and then report defects. You are not a real participant and nothing you write will be
counted as human data.

## Budget (important)
This account has a usage limit and an earlier attempt ran out before writing anything. So:
- Create your report file FIRST, with the section headings below, and fill it in as you go,
  saving after each step. A cut-off must still leave a useful report.
- Take at most 15 screenshots in total. Read visible text with innerText instead of a
  screenshot whenever possible.
- Keep scripts short; don't explore beyond the session steps.

## Your persona (<ID>)
<persona paragraph: travel-planning experience, language, device and viewport>

## Strict independence rules
- Judge ONLY from what the web page shows you. Do NOT open, read, grep or list any file under
  /home/user/wt-impl or /home/user/TourGuideAI (source code, docs, plans, drafts, evidence,
  tests), except your own output folder below. Do not read the page's JavaScript source
  either. If you need internal information, note that as a finding instead.
- Never read or write /tmp. Use TMPDIR=/home/user/wt-impl/artifacts/t.
- Do not visit external websites; links that leave 127.0.0.1 may be inspected (their target)
  but not opened.

## How to use the browser
Write CommonJS scripts (.cjs) in your output folder and run them with:
`TMPDIR=/home/user/wt-impl/artifacts/t NODE_PATH=/home/user/wt-impl/experience/node_modules node <script>.cjs`
Launch Chromium with `require('playwright').chromium.launchPersistentContext(<your output folder>/profile, { executablePath: '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome', viewport: <viewport>, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] })`
so the same browser storage is kept for the whole session (both parts). Long-running
background browser servers are not allowed here, so each script reopens the page. To keep
the visit as continuous as a real person's, make each script cover as many steps as you can
plan ahead (wait for visible changes with generous timeouts, print innerText after each
action), and avoid replaying clicks you already made. If something you see might be caused
by your script reopening the page (for example remembered progress), label it "possibly
caused by reopening" instead of reporting it as a plain defect. 3D rendering here is
software-only and slow (moving to a viewpoint can take ~30 s); allow time and do not blame
the design for speed that comes from this test machine, but do report anything that would
confuse a person regardless.
Output folder (write everything here):
/home/user/wt-impl/artifacts/realism-01/agent-walkthrough/r1-rerun/<ID>/

## The session (the moderator's words to you)
1. Consent (assume it was read to you; answer yes in character): "This is a test of a
   website, not of you. There are no wrong answers and you can stop at any time. I'll take
   written notes on what you do and say, under a code like P1, without your name. Anything
   you type stays in this browser unless you choose to share it. Is that OK?"
2. First part. Open http://127.0.0.1:4193/<part 1 link> and: "Explore this the way you would
   if a friend sent you the link. Think aloud if you like. Stop whenever you would normally
   stop." The moderator stays silent.
3. Recall (from memory, do not reopen the page): "What do you remember noticing?" "Did
   anything make you want to look again?" Then: "What do you remember about the corner
   building across the crossing?"
4. "There's an optional reflection on the page; you may skip it." Decide in character.
5. Second part. Open http://127.0.0.1:4193/<part 2 link> in the same browser storage: "Here
   is another way to see the same place."
6. "If you came back tomorrow, which way would you choose to continue, and why?" "What got
   in the way in each?"
7. "Would you leave a sentence for the next visitor?"

## Report: /home/user/wt-impl/artifacts/realism-01/agent-walkthrough/r1-rerun/<ID>/report.md
1. Persona recap (two lines).
2. Think-aloud timeline for part 1 and part 2 (in character), with screenshot file names.
3. Any choice the page offered you and what you chose, with your reason in character.
4. Recall answers (open, then about the corner building).
5. Reflection: what you did and why.
6. Comparison answers.
7. **Stepping out of the persona:** a table of defects with columns ID | where | what
   happened | why it matters | suggested severity (must-fix / should-fix / note) | exact
   reproduction steps. Include wording problems, confusing labels, controls that did not
   respond, layout problems, accessibility issues and anything misleading.
8. Problems with the moderator's script itself.
9. Limits of this simulation (one paragraph).
Do not invent anything you did not see. If something failed to load, say so plainly.

Final message to me (under 300 words): the report path, the choice you made at any offer
and why, and your top five defects with suggested severity.
