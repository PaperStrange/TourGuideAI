# Isolated captured-surface transport trial

`prepare.mjs` generates a local candidate package for R26. It verifies and copies
the exact published Kyoto baseline, then changes only generated model references
and size measurements in `surface-data.json`. The application, HTML, styles,
cameras, source photographs, original geometry and original atlas keep their
bytes. Three new assets come from the separate mature-library lossless trial.

Run from the repository root with Node 24 and the retained asset bundle:

```sh
node experience/tools/connector-surface-performance/prepare.mjs experience/evidence/realism-01/connector-surface-performance-assets/external-webp artifacts/realism-01/surface-performance/candidate-N
```

Use a fresh output directory. The package manifest hashes every generated file
and binds the original baseline and producer. Generation time changes the
manifest's bytes; its content-file inventory remains reproducible. The independent
QA producer accepts baseline/candidate directories and records their identities.

This is an isolated trial package, explicitly `publicationEligible: false`.
It does not prepare historical public URL migration. A release must preserve
existing public data/application URLs, archive the replaced canonical entry and
verify the actual hosted bytes. Smaller asset bodies alone do not prove a faster
first view, a memory reduction, physical-device fluency or full-route completion.

The source surface and photographs remain Irvin Chen / Panoramax Taiwan,
CC BY-SA 4.0. The preview retains the source attribution and original Three.js
MIT license. No new capture, floor, scale or lighting evidence is introduced.
