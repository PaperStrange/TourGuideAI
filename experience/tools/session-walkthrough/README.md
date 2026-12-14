# Session walkthrough

`walkthrough.mjs` walks the built `perspective.html` through the revised moderator script
(D24 in the [session protocol](../../sprints/realism-01/value-test-protocol.md)) for three
simulated participant setups. It is a scripted check of the flow and of the round-1 must-fix
findings. It does not stand for a person's enjoyment or preference, and it never publishes
anything.

| Setup | Language · device | First version → second version | Offer answer |
| --- | --- | --- | --- |
| `p-sim1` | EN · desktop 1440×900 | Walk & look → Map & story (`continue=0`) | Continue |
| `p-sim2` | EN · laptop 1280×800 | Map & story → Walk & look (`continue=0`) | Finish here |
| `p-sim3` | ZH · phone (Playwright `Pixel 7`, touch) | Walk & look → Map & story (`continue=0`) | Continue |

For each setup it opens a fresh browser context, as the moderator checklist does, and checks:
- the landing page names the AI guide;
- the locked "Read the guide's note" button explains itself, and arrival is announced (MF3);
- "About this place" makes no photograph claim (MF1);
- the offer, its wording and the three moments after Continue;
- the reflection starts empty in each version, names its version, and the feedback file keeps
  both versions separately (MF2, G9);
- the glossary button names exist on the page (G8);
- "Begin again" clears the record.

## Run

Serve a build, then run the tool from `experience/`:

```sh
npx vite build --outDir ../artifacts/realism-01/mf-build --emptyOutDir
python3 -I -m http.server 4194 --bind 127.0.0.1 --directory ../artifacts/realism-01/mf-build
TMPDIR=<repo>/artifacts/t EXPERIENCE_QA_CHROMIUM=<chromium> \
  node tools/session-walkthrough/walkthrough.mjs http://127.0.0.1:4194 ../artifacts/realism-01/session-walkthrough
```

Outputs go to the given folder: `walkthrough.json` (every check, timings, console errors and
failed requests), screenshots, and the downloaded feedback fixtures. The exit code is 1 if any
check fails. `WALKTHROUGH_ARRIVAL_TIMEOUT` (ms, default 300000) bounds each walk to a
viewpoint; software rendering in cloud containers makes walks far slower than on real devices,
so the recorded times are not session timings.
