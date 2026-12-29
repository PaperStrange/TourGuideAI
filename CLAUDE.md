# TourGuideAI: start here

Every session and agent on this branch reads this file first, in full. You remember nothing of
earlier work: this file, the files it points to and your task brief are all you have.
Last reviewed: 28 December 2026.

## 1. What this project is

An AI tour guide to real places for travellers worldwide, first in Kyoto, on a phone, in
English and Simplified Chinese (English first; other languages follow one by one). The goal,
agreed on 20 December 2026:
- it shows the place as it really is and tells you something worth knowing, reliably and in
  lively, local language;
- first in an AI guide's words, then joined by real contributors from the Discord community;
- it holds up beside the AI tour guiding of the large travel platforms, map apps and content
  platforms, and is never worse than the site was on 2 December 2026;
- free sources only, without wasting time or money.

The route is 1,353 m along Shijō-dōri with six sights, reached through smaller milestones that
are each long enough to play. The main view is explorable 3D with continuous walking, by day
and by night. Three ways of showing the street are tried and judged by comparison: mesh
(triangles carrying photographs), splat (soft coloured points fitted to photographs or video)
and panorama (360-degree photographs). "AI tour guiding" means AI ability behind the touring,
not chatting with a model. City and country scope, travelling together, itinerary and memoir
remain part of the goal.

The **owner** (product owner and co-director; older records say "the user") judges every
result on a Pixel 9 with Chrome. The **director**, one long-running session, agrees decisions with
the owner, hands out work and checks what comes back. Six **roles** do the specialist work.

## 2. State on 28 December 2026

A snapshot of that date. [The checkpoint](experience/docs/agent-checkpoint.md) is the dated
record, newest entry first; a checkpoint entry dated later than this section wins over it.

- **Nothing is being built.** The decision pack (19 December) and a review by three roles and
  a chair (21 December) are with the owner. The Kyoto editor, the community lead and the
  producer have not reviewed the path yet: each reviews it before its first task.
- **Review verdict:** the goal holds; the milestone and method first proposed do not.
  - The approved look (decision D21) is a drone view of one hall in Canada, so no eye-level
    bar (the quality the street must reach at walking height) exists yet.
  - No capture of the route made on foot exists, by day or night, so the one method that can
    carry the approved look, a splat from a walking capture, has no source.
  - Atmosphere (sound, pace, voice, small motion, light) was not in the plan.
  - Karasuma to Takakura is 242 m with one sight at its start: too short to play.
  - Google's 3D city model may only be displayed live, stops after 1,000 free opens a month
    and smears at eye level: private comparison only.
  - Night needs its own capture, and nothing may be tinted to look like night without a label.
- **Recommended path** (role files use these step numbers; steps 2 to 7 each end in a preview
  build, explained under [releases](experience/docs/team.md#releases)):
  1. Fix the eye-level bar: street captures made by others, opened on the owner's phone; the
     owner picks the reference. No build.
  2. Choose the stretch and see the rights: one picture comparing Karasuma to the Nishiki
     Market entrance (380 m) with Shinkyōgoku to Shijō Bridge (420 m, "the east stretch").
  3. See the mesh options at eye level beside real photographs; keep or dismiss them.
  4. Beat sheet (the planned sequence of moments in the walk) and atmosphere tests: a silent
     street against one with sound; when the guide speaks; stroll or steer; dusk.
  5. Capture brief and a rehearsal street: one nearby street, filmed once, built three ways.
  6. Recognition test with controls (a machine names the place from our own renders; a real
     photograph must pass, the old block model must fail), and a rehearsal of the credits screen.
  7. Build the chosen stretch.
  8. Chosen testers walk it. Internal release.
  9. Public site, then extend along the route. Production release, only on the owner's yes.

  Steps 1 to 4 need nobody in Kyoto. Steps 5 and 7 wait for someone to film a street.
- **Open with the owner:** fourteen questions, three of them added on 29 December. Steps 1 and 2 were delivered on 28 December (six
  references, then the stretch picture, both checked by the licensing reviewer); the owner has
  not chosen yet: [questions and defaults](experience/docs/team.md#questions-open-with-the-owner).
- **Public site:** since 20 December it shows the October version of the test page
  (`gh-pages` commit `0d28cdf`). The source of that page on this branch
  (`experience/perspective.html` and `experience/src/perspective/`) still holds the rejected
  pilot version, so **a whole-site release from this branch would bring it back**.

## 3. Read first

| Read | Why |
| --- | --- |
| The entries at the top of [the checkpoint](experience/docs/agent-checkpoint.md) dated 15 December 2026 or later (150 KB: search the rest) | What the owner decided up to 20 December and why the pilot was rejected |
| [Lessons](experience/sprints/realism-01/lessons.md) L14 to L18 | Why the pilot of 14 December was rejected while all its checks passed. L15 is older than the 3D main view: section 4 says how to read it |
| [Decision materials](experience/evidence/realism-01/decision-materials/README.md) | The proofs behind every claim about competitors and sources: 1,008 checked claims about 165 sources |
| [How the team works](experience/docs/team.md) | Roles, task briefs, usage limits, releases, how results are checked |
| Your role file, `.claude/agents/<role>.md`, if you run as a role | The question you own and what you return |

## 4. Rules that always apply

**Progress and proof**
- Progress is what the owner sees on their phone. Counts of passed checks are not progress,
  and no automated check stands in for the owner's judgement (lesson L18).
- The owner is asked for no opinion before the proofs are in: every claim about a competitor,
  product or source carries its quote, link and date.
- Proof statuses: proven, partly, wrong, unprovable. Only proven claims support a conclusion.
- Records say who said it: the owner's own words, a report of the owner's decision, or agent
  wording. Before 2 December 2026 only reports exist.
- Never fabricate tests or evidence. Never remove a real failed experiment, and do not repeat
  a failed trial with unchanged inputs.
- Never weaken a check or lower quality to get a passing number. State openly any trade-off
  that changes the experience or the quality.
- Reports to the owner lead with one overview picture or a page that opens on a phone, then
  short plain text.

**Product**
- The product is never a test instrument: no locks, gates, score forms or counters added for
  a study (lesson L17).
- Unless the owner objects, lesson L15 is read this way: an eye-level captured surface on the
  owner's phone is the main view; plain geometry is never presented as the place, and missing
  surfaces stay visibly missing; photographs carry dates; simulated light is labelled.
- Free sources only (decision D18): no billing account, card or paid membership. A payment
  is put to the owner only with solid proof of its need (owner, 28 December 2026). No supplier
  contact, paid inputs, paid hosting or purchases.

**Decisions and releases**
- Align in this order: goal, then milestone, then method. Decision material is complete when
  owner and director both agree. Problems found in a review are fixed before moving on.
- Never push to `master`. The public site branch `gh-pages` changes only on the owner's
  explicit yes. Nobody but the director releases; see [releases](experience/docs/team.md#releases).
- Test independently. Ask only for a decision or input that materially blocks progress.
- A question is answered as a question: work already agreed continues. Follow the working
  mode the environment sets; do not infer one from someone's wording.

**Privacy and outside sources** (this repository is public)
- Never put these in a file, commit or pull request: the owner's name, handles or contact
  details; the owner's private notes, messages or research; private links; session or task
  identifiers; costs; account details; model names or identifiers. The one exception: the
  attribution lines a session's own settings add to the end of a commit message.
- Outside requests (web searches, APIs) never include the project's name, the owner's name or
  any personal detail.
- Blocked websites are never bypassed. Find another legitimate source or record the block.
- Never save Google Street View, Earth or Maps imagery, or Apple imagery. Other third-party
  screenshots stay in ignored `artifacts/`. Mapillary imagery cannot be used (its terms bar
  use with route guidance, and extraction).
- Nobody contacts anyone outside the team. The owner invites people.

**Working in the repository**
- Authored changes go through a file-editing tool, never scripts, heredocs or `sed`.
- Never read or write `/tmp`: temporary files, caches and browser profiles go under ignored
  `artifacts/`. Do not repurpose `HOME`. Keep the inherited proxy and certificate settings.
- Do not reset or roll back Git or discard the owner's edits. Keep source inputs and
  historical URLs intact.
- Never load a file over 100 KB whole: search it. `appendix-proofs.json` is about 1 MB.
- No vision features unless explicitly requested: check pictures and renders by numbers and
  code (pixel values, overflow checks), not by looking.
- Mature parsers for established formats; import required libraries directly; no fake
  fallbacks. Read a library's own documentation in full before saying it misbehaves.
- Code identifiers in English, authored comments in Chinese. Python files have no top-level
  docstring or shebang. Substantial scripts live in task files.
- Plans live next to the implementation, under `experience/sprints/`. New files and branches
  follow the names already used beside them.
- Review repository issues from the current year only.
- Write plainly, with concrete outcomes and evidence: no workload judgements, invented
  terminology or unnecessary contrasts. Mermaid for diagrams, never ASCII art.

## 5. How the team works

Each piece of work goes to one role as a written task brief (routine collection may go to a helper without a role file, see [the team file](experience/docs/team.md#the-director-and-one-block-of-work)), in a fresh sub-session that the
director starts directly, never on a timer (scheduled sessions did not run on 10 and 11
December 2026, and nobody was warned). The roles are `technical-artist`, `experience-designer`,
`licensing-reviewer`, `kyoto-editor`, `community-lead` and `producer`, each with a standing
brief in `.claude/agents/`. The rest is in [team.md](experience/docs/team.md).

## 6. Commands that work

Run on 22 December 2026 in a fresh clone of this branch, with Node 22.23.5 and Python 3.13.18
(`experience/package.json` asks for Node 24 or later; Node 24 was not tried). Each command
starts at the repository root, after `mkdir -p artifacts/t && export TMPDIR=$PWD/artifacts/t`.

| Purpose | Setup | Command | Result |
| --- | --- | --- | --- |
| Gates (17 automated checks of repository rules) | No install. `origin` must be the hosted repository and reachable: one gate asks it which branches exist | `node iteration/tools/run-gates.mjs` | 17 of 17 pass |
| Verifier (local link targets, JSON, file hashes) | `python3 -m pip install --target artifacts/realism-01/tooling -r experience/sprints/realism-01/requirements.txt` | `PYTHONPATH=artifacts/realism-01/tooling python3 experience/sprints/realism-01/verify.py --root .` | Exit code 0 |
| Unit tests | `cd experience && PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm_config_cache=$PWD/../artifacts/t/npm-cache npm ci` | `cd experience && node --test tests/*.test.mjs` | 245 of 245 pass |
| Build | The same `npm ci` | `cd experience && npx vite build` | Builds, with a chunk-size warning |

## 7. Where things are

- **This branch, `chore-sow-delivery-plan`:** the 2026 app in `experience/` (Vite and
  Three.js); plans, decisions and lessons in `experience/sprints/realism-01/`; evidence in
  `experience/evidence/realism-01/`; the route in
  `experience/src/neighborhoods/shijo-east/geography.json` (175 KB: search it) and
  `city-packs/kyoto-shijo/`; tools in `experience/tools/` and `iteration/tools/`.
- **`master`:** the 2025 MVP and the handover of 2 December 2026
  (`docs/handOff/agent-handover.md`). The handover is **archived history**: its working rules
  are carried into section 4. Do not edit it and do not follow its "next task".
- **`gh-pages`:** the public site.
- **`.cursor/rules/`:** rules from the 2025 MVP, kept as history; they do not apply here.
- **Publishing tool:** [perspective-release](experience/tools/perspective-release/README.md)
  replaces only the pages it is told to and writes a receipt. It does not push.
- **Not in the repository:** the private decision page (the director gives its link in the
  task brief when needed) and about 1 GB of private proofs on the director's disk, which a
  separate session cannot reach.

## 8. When unsure

- A fact here disagrees with the repository: say so in your result; do not choose silently.
- Your task brief leaves a point out (where to write, a limit, what "done" means): use
  [the defaults in team.md](experience/docs/team.md#when-a-brief-leaves-a-point-out).
- The work leaves your role's question: stop and hand back to the director with what you found.
- A source is blocked or a claim cannot be proven: record it as blocked or unprovable.
- You are about to release, push to a branch your task brief does not name, contact someone
  or spend anything: do not. Ask the director.
