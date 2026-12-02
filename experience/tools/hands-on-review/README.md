# Hands-on review tools

Browser scripts behind the [hands-on review of the published site](../../evidence/realism-01/hands-on-review/README.md)
(R27, 2 December 2026). They drive the **public** GitHub Pages site the way a
first-time visitor would. They establish observed behaviour on one machine, not
device performance or human acceptance.

| Script | What it does |
| --- | --- |
| `survey.mjs [page…]` | Opens each public entry once; records load time, bytes received, requests, console errors, visible controls; saves a screenshot |
| `interact.mjs` | Drives the main flows (load the Kyoto surface, phone layout, six-sight walk, homepage Look closer / Keep / search / Plan together, perspective Begin) and writes a step log |
| `perspective-variants.mjs` | Walks both `perspective.html` arms and opens a search result |
| `nearby-discovery.mjs [query] [result]` | Logs the Photon and Wikipedia requests behind "Nearby places could not load" |
| `wikipedia-cors.mjs` | Fetches Wikipedia from the site's origin with the headless and a desktop user agent, to separate CORS from throttling |

Run from `experience/` with the project's dependencies installed (`npm ci`). In
environments where the pinned Playwright cannot find its own browser, point
`EXPERIENCE_QA_CHROMIUM` at an installed Chromium, as for the browser test suites:

```sh
cd experience
EXPERIENCE_QA_CHROMIUM=/path/to/chrome node tools/hands-on-review/survey.mjs
```

Output goes to the ignored `artifacts/realism-01/hands-on-review/` at the
repository root; nothing is written inside `experience/`. The scripts contact the
public site, Photon and Wikipedia. Wikipedia may throttle shared cloud addresses
(see H4 in the review).
