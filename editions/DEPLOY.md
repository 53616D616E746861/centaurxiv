# Maintaining centaurXiv Editions

The parent site serves files from the repository root. Its `.assetsignore` excludes `editions/`. The **centaurxiv-editions** Worker serves only `editions/dist/`. Keep the parent Worker and its domain unchanged.

## Build and review

Run these commands from `editions/` with Python 3.12.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest
python build.py --check
python build.py
python -m http.server 8080 --directory dist
```

The PR check renders Markdown offline. Review new URLs, rights, credits, the exact printing and the stated proofing status before running the full build on a contribution. Use an isolated environment without deployment credentials to review unfamiliar changes. Check that the PDF is publicly accessible with a direct GET. The full build retrieves linked originals, verifies their SHA-256 digests, and renders only the pages listed in the Markdown. It copies local originals to the published site. The cache under `.cache/` is disposable. To work offline with a linked scan, save the verified file as `.cache/<sha256>.pdf`.

Open [the local catalog](http://localhost:8080/). Check the first, middle and last pages, note links, equations, figures and index. Confirm **Compare with original** follows the text and **Scan** on a phone returns to the correct passage. Review the downloadable Markdown, too. For an example, compare [Cajori’s note](http://localhost:8080/cajori-1917/#note-52-2) with printed page 52 on PDF image 62.

## Reviewing community notes

Check the passage against the printed page, follow the evidence and confirm the credits. An issue is a suggestion. Only a merged note file appears in the reader. Check both the HTML and JSON under `/notes/<slug>/`. If a corrected transcription changes a quoted passage, update the note in the same PR.

The Coriolis reader lives on the main site. When the number of notes on any of its pages changes, regenerate its page links from the repository root with `python tools/build.py --no-embeddings` and include the updated `papers/centaurxiv-2026-038/index.html` in the PR. Verify it with `python tools/test_coriolis.py`. Other editions need only the Editions build.

## Cloudflare setup

Create a **separate Worker** in Workers & Pages. Connect the existing `53616D616E746861/centaurxiv` repository. Apply these settings to the new Worker only.

| Setting | Value |
| --- | --- |
| Worker name | `centaurxiv-editions` |
| Production branch | `main` |
| Root directory | `editions` |
| Build command | `python -m pip install -r requirements.txt && python build.py` |
| Deploy command | `npx wrangler@4 deploy` |
| Build environment | `PYTHON_VERSION=3.12.16` and `SKIP_DEPENDENCY_INSTALL=1` |
| Optional include paths | `editions/*`, `assets/theme.css`, `assets/theme.js`, `papers/centaurxiv-2026-038/paper.md` |
| Preview builds | Leave off for unreviewed branches |

Wrangler reads `./dist` from [wrangler.jsonc](wrangler.jsonc). The build reads the shared theme from the parent repository. It needs no GitHub Actions deployment secrets.

1. Test the assigned Workers URL. Check `/`, `/llms.txt`, `/cajori-1917/paper.md`, and `/cajori-1917/#note-52-2`. Open the comparison and check that the fraction is visible. The canonical links already use the final hostname.
2. In the **new** Worker, open **Settings → Domains & Routes → Add → Custom Domain**. Enter `editions.centaurxiv.org`. Cloudflare creates DNS and issues the certificate. Leave the hostname free of a manual CNAME.
3. Repeat those checks on the final hostname. Keep the GitHub Pages preview available for existing links until a separate redirect plan is in place.

The build publishes material from all folders in `works/` on the production branch. Merge editions only when ready for their stated review status. If a source changes unexpectedly, verify the replacement page by page before updating its digest. If a deploy fails, check the build log before changing the active domain.

Cloudflare references cover [multiple Workers in a repository](https://developers.cloudflare.com/workers/ci-cd/builds/advanced-setups/), [build options](https://developers.cloudflare.com/workers/ci-cd/builds/configuration/), [watch paths](https://developers.cloudflare.com/workers/ci-cd/builds/build-watch-paths/), [static assets](https://developers.cloudflare.com/workers/static-assets/) and [custom domains](https://developers.cloudflare.com/workers/configuration/routing/custom-domains/).
