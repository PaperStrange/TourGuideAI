# Independent eastward source audit · 2 December 2026

| Independently checked evidence | Actual result |
| --- | ---: |
| Frozen intake files | 105 |
| Nikon fitting / reserved Nikon / phone evaluation roles | 6 / 2 / 6 |
| Unchanged role declarations | 3 |
| Earliest declaration | 05:09:33.326186 UTC; before every retained attempted image download |
| Repeated primary-image decodes | 14 HD + 14 SD |
| Exact COLMAP Bitmap / Pillow primary RGB equality | 14 / 14 HD images |
| Exact byte/RGB duplicate groups, including across roles | 0 |
| Calendar-date conflicts | 2 phone records: ranks 21799 and 21800 |

The [actual report](report.json) retains each role, source identity, response hash,
decoded primary RGB identity and native decoder comparison. All eight Nikon HD
files are MPO-marked containers declaring three frames; this audit decodes frame 0
only. Their primary RGB arrays match native COLMAP exactly. The six phone HD files
also match. Additional MPO frame availability and original camera-file identity
remain unverified.

Source metadata declares **ravidwivedi / MapComplete, CC BY-SA 4.0** consistently
across the earlier catalog and resolved item records. The two date conflicts keep
their January 2026 STAC/DateTimeOriginal values and December 2025 Image.DateTime
values. Clock offsets have no independently verified timezone interpretation.
Photographer identity is shared across the records. These observations supply no
independent capture-family or physical camera-center qualification.

The [manifest](manifest.json) retains four audit/producer records and binds 109
dependencies. HD files remain ignored. [Offline verification](../../../tools/connector-east-source-qa/README.md)
repeats SD decoding, metadata, roles, dates, rights and receipt checks without
external images; the historical fourteen-HD native decoder check remains clearly
separate. Exact hashes do not measure perceptual uniqueness, façade/ground overlap,
geometry, metric scale or full-route quality.
