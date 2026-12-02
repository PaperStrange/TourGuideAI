# Lossless native mip residency · 2 December 2026

The bounded prototype preserves every native mip value and every tested camera
pixel while reducing the logical texture/target allocation below 96 MiB.

| Measured property | Original viewer | Explicit native RGB mip residency |
| --- | ---: | ---: |
| Atlas dimensions / native levels | 4096² / 13 | Unchanged |
| Complete native RGB comparison | Reference | **67,108,863 bytes exact**, all thirteen levels |
| Four matched rendered views | Reference | **Zero differing pixels**, in both completed comparisons |
| Final logical texture + framebuffer storage | 107,961,720 B | **85,592,099 B / 81.63 MiB** |
| Observed peak logical storage | 107,961,720 B | **89,478,552 B / 85.33 MiB** |
| Visible drawing buffer / MSAA | 760 × 760 / 4 samples | Unchanged |
| Lower-mip CPU retention | None | 16,777,215 B, plus the decoded source image |
| Native control/lifecycle checks | 13 per run | 13 per run; two completed comparisons, **52 total checks** |

The [format probe](format/result.json) first confirmed that direct native
`generateMipmap` on `SRGB8` fails with error 1282 (`INVALID_OPERATION`); uploading
RGB bytes succeeds, but the tested format is not color-renderable. Linear RGB8
and sRGB RGBA8 control formats succeed. The failed approach remains recorded.

The working experiment uses public APIs: it creates native `SRGB8_ALPHA8`
mipmaps while the not-yet-visible drawing buffer is 1×1, reads their exact RGB
bytes, releases the temporary texture, then uploads all levels to `SRGB8` and
uses Three's `ExternalTexture`. The final visible canvas retains its size,
antialiasing, geometry, UVs, filters and scene shader. Every native alpha checked
in these runs is opaque. The [full mip trial](full-mips/result.json) independently
samples every resident texel at its exact mip level and compares all channels.
Its [four-view compositor comparison](full-mips/pixel-comparison.json) is exact.

The [allocation trial](allocation/result.json) records actual storage calls,
deletion order, placeholder textures and framebuffer estimates. Its
[four-view comparison](allocation/pixel-comparison.json) is also exact. Twelve
photo/surface/camera cycles per variant produce no new storage or live-object
growth. Physical driver padding, backing buffers, compositor storage and device
fluency remain unknown; the budget result is explicitly **logical**.

Initial readback added substantial main-thread work. Recorded timings are
exploratory observations; concurrent cloud work was possible in the allocation
run, so they establish no comparative speed or latency acceptance. The current
helper subsequently adds 128-row scheduling yields, nonblocking GPU-fence waits,
explicit context-loss/restoration hooks and an optional certificate bound to
the loaded container and retained decoded RGBA hash. That certificate can skip
the already-verified base alpha scan while retaining every native lower mip.
Those later integration changes require the separate release QA; these initial
reports do not claim to test them.

The [UV audit](uv/result.json) found UVs within the first 29.59% of atlas height
and sixteen conservatively intersected 512-pixel tiles. Cropping was not admitted:
coarse mip and wrap-boundary samples need preservation. The selected approach
keeps the entire atlas and mip chain instead.

The [attempt index](attempts/index.json) preserves the initial module-MIME setup
failure, followed by the two completed comparisons. Original package identity,
candidate module overrides, exact producers, source/date/location/rights and all
file hashes are in [the manifest](manifest.json). Source photography and derived
surface: Irvin Chen / Panoramax Taiwan, CC BY-SA 4.0, Kyoto west of the route
start. Three.js is MIT licensed; external specification reference rights are
recorded in [upstream records](upstream/records.json).

[Reproduction and offline verification](../../../tools/connector-surface-residency/README.md)
preserve the direct-format failure and historical prototypes. No screenshot has
been visually graded. This evidence does not qualify physical-device fluency,
real-world scale, ground, independent discovery or the full six-sight route.
