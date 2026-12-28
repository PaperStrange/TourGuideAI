# Stretch choice (step 2 of the path)

28 December 2026. Step 2 of the path in [the start-here brief](../../../../CLAUDE.md): one
picture for the owner's phone that sets two stretches of the route side by side, so that the
owner can choose which is built next (question 1 in
[team.md](../../../docs/team.md#questions-open-with-the-owner)). The experience designer drew it
by script; the licensing reviewer checked and corrected it the same day.

**Nobody, person or agent, has looked at the picture.** Everything below was checked by numbers
and code.

The picture is the owner's decision material and is kept on the private page, not here.
`scripts/draw_stretch_choice.py` draws it again from `stretch-choice.json`.

## The two stretches

| | A · Karasuma to the Nishiki Market entrance | B · Shinkyōgoku to Shijō Bridge |
| --- | --- | --- |
| Route edges, counted from the west end | 1 to 8 | 25 to 54 |
| Length | 379.84 m | 420.03 m |
| Walking time at 1.0 m per second | 6 min 20 s | 7 min 0 s |
| Sights | 2: the Mitsui frontage at its start, the Nishiki Market entrance at its end | 3: Takase River, Pontochō entrance and Shijō Bridge, all within its last 96 m |
| Commons files within 40 m of an edge midpoint | 188, of which 134 are titled "Restaurant" | 237 |
| Flickr photographs picked at the sights | 35, of which 8 at night | 41, of which 12 at night |
| Open city model within 25 m | 60 buildings as blocks (LOD2) | 84 buildings as blocks, and 4 finer ones (LOD3) beside its last 88 m |
| Open 360 photographs | 4 at the Karasuma corner, CC BY-SA 4.0 | none |
| Longest part with no open photograph | 132 m on Takakura-dōri | none: every edge has 19 or more nearby |

The designer's pick, labelled on the picture as a judgement, is B, at the cost of a first 324 m
with no sight. The default set on 21 December, if the owner does not answer, is also B.

## What was checked

- **Layout, by the designer's script:** 17 checks, all passing on the corrected picture
  (1080 × 15,054 px, smallest text 40 px): canvas, text size, nothing outside the canvas or its
  container, no overlap, contrast, glyphs, every number drawn comes from the data file and
  every mark matches it. See `layout-proof.json`.
- **Phone, by script:** in a browser set up as a Pixel 9 the picture is shown edge to edge, one
  picture pixel per screen pixel, with no sideways scroll. See `phone-check.json`. This is a
  desktop browser told to behave like the phone, not the phone.
- **Numbers, by the licensing reviewer:** lengths, times and positions recomputed from the route
  file (`rights-check/route-recomputed.json`) and every photograph count recounted
  (`rights-check/photos-recounted.json`). The director repeated the lengths, the times and the
  per-edge Commons counts with a one-off script: 8 of 8 and 30 of 30 edges match the route file.
- **Rights and facts, by the licensing reviewer:** 33 points, of which 19 confirmed, 7
  corrected, 6 not provable either way and 1 wrong. See `rights-check/check.json`.

## What the rights check changed

- **Words on the picture, no number.** The licences read "sample confirmed" in place of
  "unreviewed": 63 of the 501 counted photographs were read at their sources on 28 December and
  all 63 match. The four 360 photographs are CC BY-SA 4.0, so a no to share-alike (question 6)
  removes them too. Two of B's picked photographs carry only a Public Domain Mark, which is a
  label and not a licence. `stretch-choice-before-check.json` is the data as first drawn.
- **Step 1's method.** SuperSplat pages were opened by script, and that platform's terms forbid
  automated access. No script opens SuperSplat or PlayCanvas pages again.
- **Step 1's record.** Corrected in
  [eye-level-references](../eye-level-references/README.md#corrections-after-the-rights-check-28-december-2026).
- **Question 13.** The covered-street splat (R1) may be used under CC BY 4.0 with the credit
  line recorded in `rights-check/result.json`; a person downloads it with the page's own button.
  The owner has not agreed yet.

## Not checked

- How the picture looks: nobody has seen it, or any photograph counted on it.
- The licences of the 438 photographs outside the sample: read on 19 December, not again.
- Whether each uploader is the true author; whether two of the 76 picked photographs are night
  or day; whether an openly licensed walking video exists anywhere.
- The notes on the sights: they come from the facts file and the Kyoto editor has not checked them.
- People who can be recognised, number plates and shop signs: no licence clears them.

## Conditions for use

The reviewer's conditions (credit lines, share-alike, the source line of the city model, items
that may only be linked) are listed in full in `rights-check/result.json` under
`conditions_for_use`. One rights row is kept for every file actually used, and its licence is
read again at the source on the day the file is taken.

## Files

| File | What it is |
| --- | --- |
| `stretch-choice.json` | Every number and line of text on the picture, each with its source file and field. Corrected by the reviewer by hand |
| `stretch-choice-before-check.json` | The same file as first drawn |
| `layout-proof.json` | Every box, mark and line of text drawn, and the 17 checks |
| `phone-check.json` | The layout in the phone-sized browser |
| `commons-files-by-stretch.json` | The 425 Commons files counted, with licence and title |
| `designer-result.json` | The designer's result as handed in: reasoning steps from evidence to recommendation, sources and what was not checked. It describes the picture before the corrections (1080 × 14,682 px) |
| `scripts/` | The scripts that built the data, drew the picture and checked it in the phone-sized browser, under their working names. `build_stretch_data.py --overwrite` would remove the reviewer's hand corrections |
| `rights-check/` | The reviewer's record: `check.json` (the 33 points with proofs), `result.json` (verdict, conditions, what needs the owner), the samples read at their sources, the quotes verified, the recounts, the log of web requests, and the scripts used under `scripts/` |

Paths inside these records that begin with `/home/user/wt-impl/artifacts/` are where the files
stood while the work ran. The same files are in this folder.
