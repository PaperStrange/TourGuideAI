# Kyoto eastward image intake · 2 December 2026

Fourteen existing MapComplete records near declared route chainage 863–869 metres
now have exact highest-resolution and SD service images available for a bounded
overlap experiment. Photographs are credited to **ravidwivedi / MapComplete** and
declare **CC BY-SA 4.0**. The [source audit](../connector-route-sources/README.md)
remains unchanged. Repeated declared GPS coordinates establish no actual optical
center coincidence or stereo baseline.

[View all fourteen original source photographs](../connector-east-gallery/README.md).

| Predeclared role | Images | Native metadata and acquisition |
| --- | ---: | --- |
| Nikon fitting | 6 | Ranks 888, 889, 890, 891, 892 and 894; 6000 × 4000; Nikon D5300, 18 mm; 27 mm equivalent EXIF prior |
| Reserved Nikon views | 2 | Ranks 885 and 893; excluded from fitting |
| Phone evaluation candidates | 6 | Ranks 895–898 and 21799–21800; OnePlus QCAM-AA; excluded from fitting |
| Exact service images | 28 | All 14 HD primary images and 14 SD images decoded; total response bodies 97,107,160 bytes |
| Duplicate content check | 14 / 14 | Distinct HD byte hashes and distinct decoded primary RGB hashes |
| Retained source evidence | 105 files | Assignment, exact metadata, SD photographs, all HD receipts and acquisition attempts |

The [assignment](assignment.json) fixes every UUID and role. The earliest
[declaration](history/run-01/assignment.json) predates all attempted image
downloads; the verifier checks unchanged member roles across every retained
attempt. The [successful acquisition](acquisition.json) records complete byte
hashes, primary RGB hashes, dimensions, orientation and actual native EXIF.
Source catalog asset aliases and resolved item asset URLs remain separate fields.

The eight Nikon HD responses are JPEG-compatible MPO-marked containers declaring
three frames. This experiment decodes **primary frame 0 only**. Additional frame
availability is unqualified, and embedded frames supply no additional camera
identities. The original service bytes remain unchanged. The six phone HD files
and all SD files decode as JPEG. Native camera-original byte identity is unknown;
HD means the highest-resolution file supplied by the service.

All photographs name the same photographer. Two phone records have January 2026
STAC/DateTimeOriginal values while their Image.DateTime fields identify December
2025. These records retain both fields; they provide no verified independent
capture family. All reserved photographs remain evaluation candidates until an
actual fitted model and valid query localization exist.

The initial two acquisition attempts retain their assignments, executed producers,
metadata, completed download receipts and error logs. Their outcomes remain
separate from the completed 28-image intake. No geometry, visible-surface overlap,
ground, metric scale, lighting change or full-route acceptance is established by
this acquisition. Follow-on geometry must estimate camera poses from image
evidence without substituting declared GPS positions.

The [manifest](manifest.json) identifies sources, dates, rights, methods,
limitations and exact hashes. All HD files remain in ignored artifacts; SD
photographs and HD response identities survive checkout. [Reproduction and
offline verification](../../../tools/connector-east-images/README.md) retain the
source-role boundaries.
