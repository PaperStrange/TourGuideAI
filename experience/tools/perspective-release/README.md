# Test-page release

`prepare-publication.mjs` prepares a scoped GitHub Pages publication of the R27 test page
(`perspective.html`). The live root site was last rebuilt on 19 October 2026; later
releases only added preview folders. This tool keeps that site intact.
- It replaces `perspective.html`.
- It adds only the new hashed files that page needs: the static and dynamic imports from the
  Vite manifest, their CSS and assets, and the source maps of the new scripts.
- Scripts already published with identical bytes keep their published source maps. A source
  map records source paths relative to the build folder, so a build under `artifacts/`
  differs from the original `experience/dist` build in those paths only.
- Every other published path keeps its bytes.
- If any file the page needs already exists on `gh-pages` with different bytes, the tool
  stops: it never overwrites a file that other pages share.

It works in its own Git index, like the preview publication tool in
[connector-surface-release](../connector-surface-release/README.md). It writes a commit
whose parent is `origin/gh-pages`, plus a receipt with every file's action, size and
SHA-256. It does not push.

From the repository root, with a clean working tree and `origin/gh-pages` fetched:

```sh
cd experience && npx vite build --manifest --outDir ../artifacts/realism-01/perspective-release/dist --emptyOutDir && cd ..
node experience/tools/perspective-release/prepare-publication.mjs \
  artifacts/realism-01/perspective-release/dist artifacts/realism-01/perspective-release/publication-N
git push origin <commit from the receipt>:refs/heads/gh-pages
```

Use a new publication folder each time. Publish only with the user's approval. After
GitHub Pages deploys, fetch every published file over HTTPS and compare it with the receipt.
Then run the [session walkthrough](../session-walkthrough/README.md) against the public
origin before sending participant links.
