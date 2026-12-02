# Reset screenshot repeatability · 2 December 2026

The six earlier compositor failures came from incomplete screenshot framing.
Playwright's automatic scroll left a fractional bottom edge outside the viewport.
Centering the entire canvas before capture fixes the measurement without changing
the application, rendering, crop dimensions or pixel-comparison threshold.

| Actual observation | Original capture | Full-visibility capture |
| --- | --- | --- |
| Desktop English ranks 69–71, first capture | Canvas y=142.15625…900.15625 in a 900-pixel viewport | Entire rounded canvas rectangle lies inside viewport |
| Same views after native Reset | Canvas y=0.15625…758.15625 | Same full-visibility precondition applied |
| Original differing region | Bottom screenshot row: 754 pixels, 2,262 RGB channels; maximum difference 46 | Zero differing pixels |
| Four views × English/Chinese × desktop/mobile | Six uncentered desktop failures reproduced | **All 16 Reset compositor comparisons exact** |
| Complete drawing buffers, both capture policies | All 32 Reset comparisons exact | All 32 original/centered buffer comparisons exact |
| Camera and draw count while framing | Recorded before capture | Exactly unchanged by scrolling |

The compositor image is 758 × 759 on desktop because its fractional CSS position
is rounded to screenshot pixels; its native drawing buffer is 760 × 760. The
original first screenshot's final row extends below the 900-pixel viewport. After
Reset, automatic scrolling chooses the opposite edge and that row becomes fully
visible. Actual DOM rectangles, scroll positions and complete PNGs reproduce this
difference. This explains why unchanged 3D buffers coexisted with screenshot
failures. Mobile uses a 347 × 347 buffer and a 345 × 346 compositor capture.

The fix explicitly calls `scrollIntoView` with `block: 'center'`, waits two
animation frames, and requires the floor/ceiling bounds of the entire canvas to
fit inside the viewport. It verifies unchanged camera state and draw count before
taking the normal full-element screenshot. No bottom row is removed and no
tolerance is relaxed. Native view selection, language switching and Reset remain
part of the tested journey.

The first diagnostic also tested absolute canvas positioning and square border
styling. Neither removed the viewport clipping; their nine failing comparisons
remain in [probe-01/comparison.json](probe-01/comparison.json). Those CSS variants
are not proposed for production. The second diagnostic retains both original and
correctly framed English/Chinese desktop/mobile runs in
[probe-02/result.json](probe-02/result.json) and its
[comparison table](probe-02/comparison.json).

The published source package and runtime are unchanged. Original screenshots and
failed experiments remain retained. This resolves capture repeatability in the
tested environment; it does not establish physical-device fluency, visual grading,
memory acceptance or completion of the full Kyoto walking route.

Source photographs and derived surfaces: Irvin Chen / Panoramax Taiwan,
CC BY-SA 4.0. Three.js is MIT licensed. [The manifest](manifest.json) records
source, date, rights, location, method, limits and hashes. The
[tool instructions](../../../tools/connector-surface-recovery/README.md) include
offline pixel recomputation and source bindings.
