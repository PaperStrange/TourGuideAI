# How the team works

22 December 2026. This file holds the detail that would make [the start-here brief](../../CLAUDE.md)
too long to read in full. The rules in the brief always apply; nothing here replaces them.

## Who does what

- **Owner:** product owner and co-director. Judges every result on their own phone.
- **Director:** one long-running session. It talks with the owner, agrees decisions, writes
  task briefs, starts roles and checks what comes back. It keeps as little as possible in its
  own conversation.
- **Roles:** six specialists, each owning one question. Their standing briefs are in
  `.claude/agents/`, one file per role name.

| Role | The question it owns | Reviewed the path on 21 December 2026 |
| --- | --- | --- |
| `technical-artist` | Which method reaches the owner's texture and lighting bar at eye level, on a phone, by day and night, with continuous walking, from free sources | yes |
| `experience-designer` | What makes the walk feel like being there, and what makes touring with AI ability creative, unique and fantastic | yes |
| `licensing-reviewer` | What may be used on a free public site that is open to donations, and on what conditions | yes |
| `kyoto-editor` | Whether what the guide says is reliable, specific and lively, and how voices from different places work | no |
| `community-lead` | How Discord contributors join (consent, credit, moderation, weight) and who can film a street | no |
| `producer` | How the route breaks into milestones the owner can judge on a phone, in what order, on what timeline and usage budget | no |

```mermaid
flowchart LR
  O[Owner] -->|"agrees goal, then milestone, then method"| D[Director]
  D -->|"written task brief"| R[One role in a fresh session]
  R -->|"files with proofs"| D
  D --> C{"Do the proofs and the end result hold up?"}
  C -->|"no: back with the defects"| R
  C -->|"yes: one picture or phone page first"| O
```

## The two ways a role runs

A role always starts from a written task brief and remembers nothing.

| | Agent inside the director's session | Separate cloud session |
| --- | --- | --- |
| Sees this branch | yes | yes; on 22 December 2026 a test session checked out the latest commit in under two minutes |
| Sees the private decision page and its database | yes | yes, when the brief gives the link |
| Sees the director's private files on disk | yes | no |
| Sees the director's memory notes | not to be relied on | no |
| Web search and its own sub-agents | yes | yes |
| Good for | reviews, research, checks and pictures that need the private proofs | long building work on the code |

A separate session is told in its brief which role file to read first. Sub-sessions are
started directly by the director, never on a timer.

## What every task brief contains

1. The goal of the task and what it is for.
2. What is already known or ruled out.
3. The files to read first.
4. The output wanted, its format and where to write it. For a separate session, also the
   branch it may push to: the director cannot read that session's disk.
5. The limits: reading budget, number of web requests, no `/tmp`, the privacy rules, and the
   rule on scripted access below.
6. What "done" means.

Three more rules:
- Results come back as files or structured data, never as a retelling from memory.
- A brief never asks for transcripts or a "chain of thought". On 20 December 2026 a safety
  filter stopped an agent whose brief asked for that. Ask for the reasoning steps from
  evidence to recommendation, and hand over extracted inputs.
- Before a script or a scripted browser opens a site, the agent reads that site's terms on
  automated access and its `robots.txt`, and obeys both. On 28 December 2026 the licensing
  reviewer found that step 1 had opened SuperSplat pages by script although that platform's
  terms forbid automated access. No script opens SuperSplat or PlayCanvas pages: a person does.

## When a brief leaves a point out

A role does not guess a missing point. The rules in the brief apply whether or not the task
brief repeats them. For the rest, these defaults hold:

- **No place for the result:** return the whole result in your reply. Files you have to make
  (a picture, a page) go under ignored `artifacts/`, with their paths in the reply. Commit
  and push nothing.
- **No format:** Markdown, with the parts your role file lists under "What you return".
- **No number of web requests, or no stop:** do the task once, use as few requests as it
  needs, report how many, and start no further round on your own.
- **No "done":** the "Done means" section of your role file.
- **Anything else unclear:** do the part that is clear, and list what was missing at the top
  of your result.

## Questions open with the owner

Eleven questions were put to the owner on 21 and 22 December 2026. On 28 December the owner
answered 5 and 10 and part of 4, so those rows are gone or shortened; the other numbers are
unchanged. Questions 12 and 13 came out of step 1 the same day. Each default applies until the
owner answers. When the owner answers, the director records it in the checkpoint and removes
the question here.

| | Question | Default |
| ---: | --- | --- |
| 1 | Which stretch is next? | The east stretch (Shinkyōgoku to Shijō Bridge). The comparison picture of step 2 has been with the owner since 28 December 2026 |
| 2 | Can anyone film 100 m of a nearby street, by day and after dark, with a written grant? | Only the steps that need no capture run |
| 3 | Must night be captured at night? | Yes; an evening relit from day only as a labelled experiment |
| 4 | May the walk rely on sound? (The phone is settled: a Pixel 9 with Chrome.) | Sound on after the first tap, captions always |
| 6 | May our 3D be built from share-alike photographs (what is built from them must be shared under the same licence)? | Yes, with CC0 and CC BY photographs first. A no would remove 76 of the 501 photographs counted in step 2 and the four open 360 photographs at the Karasuma corner |
| 7 | What does the AI do behind the touring? | It prepares the guide's lines and voices ahead of time, and the page picks what to say from where the visitor looks and lingers; no chat box and no live AI call |
| 8 | Nobody can film in Kyoto for now (owner, 28 December 2026). What follows? | Kyoto stays first; search for openly licensed walking video; compare methods on the rehearsal street |
| 9 | How is this milestone accepted? | The owner's judgement on their phone plus chosen testers; the old benchmark (32 participants, laptops, file-size gates) waits for a public release |
| 11 | What happens to the handover on `master`? | Untouched; the brief marks it as archived |
| 12 | Which of the six [eye-level references](../evidence/realism-01/eye-level-references/README.md) sets the bar by day and by night, or does none? | No bar is set; step 3 compares the methods against all six |
| 13 | May the openly licensed splat of a Kyoto covered shopping street stand in for the rehearsal street, for the splat method only? | Not used until the owner agrees. Checked on 28 December 2026: its licence, CC BY 4.0, allows it with credit; a person downloads it, and an account, if the page asks for one, is the owner's decision |

## Usage

Usage is limited by a five-hour allowance and a weekly allowance; the figures below are
percentage points of each. The owner's rule: watch the five-hour limit, control usage through
the effort level (the setting for how much reasoning an agent spends) and rely on
sub-sessions. Role files set no effort level: a role runs at the level the owner has set,
which is the highest level since 28 December 2026.

- Before any run with more than one agent, the director takes a fresh usage reading.
- One agent at a time, at the effort level the owner has set.
- Stop at 80% of the five-hour allowance and at 90% of the weekly one.

| Measured | Result |
| --- | --- |
| 21 December 2026: three roles and a chair, one at a time, medium effort | 14 minutes; about 22 points of the five-hour allowance and 3 of the weekly one |
| Two agents in parallel at high effort | about 15 five-hour points in two minutes |
| One step in the director's long conversation | about 3 to 4 five-hour points, which is why work moves into fresh sessions |
| 28 December 2026: one agent at the highest effort level | 17 five-hour points in 47 minutes on its own; 28 points in 41 minutes with the director working beside it |

## Releases

Agreed on 21 December 2026. No role releases anything; the director does, with the owner.

| Kind | Where | For whom | When |
| --- | --- | --- | --- |
| Preview build | a private link | the owner only | one per iteration; steps 2 to 7 of the path each end in one or more |
| Internal release | a private link | the owner and testers the owner chooses | step 8 of the path |
| Production release | the public site (`gh-pages`) | everyone | step 9 of the path, only on the owner's explicit yes |

The site is free to use and open to donations.

## How results are checked

1. **By the end result.** The director opens what was produced: the page on a phone-sized
   screen, the file, the numbers. Passing checks alone prove nothing (lesson L18).
2. **By the proofs.** Each claim carries its quote, link and date, and a status: proven,
   partly, wrong or unprovable. Only proven claims support a conclusion.
3. **By a second reader.** A review is done by an agent that did not write the work.
   Problems found are fixed before moving on.
4. **By the repository's own checks,** listed in [the brief](../../CLAUDE.md#6-commands-that-work).
5. **By the owner,** on their own phone. That judgement decides.

After a task, the director records the outcome in
[the checkpoint](agent-checkpoint.md), newest entry first.

## Keeping these files right

- The brief stays under 200 lines, the published target for such a file, so that it can be
  read in full. It carries one dated snapshot of the state; the dated record is the
  checkpoint.
- When a rule changes, change it in one place and remove the old wording. Two rules that
  contradict each other are worse than none.
- A role file changes when the role's question, limits or output change, or when a default
  it quotes from the open questions is answered.
- After any change to these files, run the gates and the verifier from section 6 of the brief.

These files follow published guidance, read on 22 December 2026 (the three documentation
pages show no date):

| Practice used here | Source |
| --- | --- |
| "target under 200 lines per CLAUDE.md file. Longer files consume more context and reduce adherence." | <https://code.claude.com/docs/en/memory> |
| "group related instructions under markdown headers and bullets"; "Write instructions that are concrete enough to verify" | same page |
| The start-here file holds what cannot be worked out from the code, such as "the exact test, typecheck, and lint commands" and "Decisions that aren't in the repo" | <https://code.claude.com/docs/en/best-practices> |
| "Design focused subagents: each subagent should excel at one specific task"; "Make each description specific enough to route to the right subagent" | <https://code.claude.com/docs/en/sub-agents> |
| A fresh agent "doesn't see your conversation history", so the brief must carry the context | same page |
| Each agent needs an objective, an output format, guidance on sources and clear boundaries; results are stored as files and passed by reference | <https://www.anthropic.com/engineering/multi-agent-research-system> (13 June 2025) |
| Keep what an agent reads small and high in signal; keep notes outside the conversation | <https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents> (29 September 2025) |
| Start with the simplest arrangement; pause for a person at checkpoints | <https://www.anthropic.com/engineering/building-effective-agents> (19 December 2024) |
