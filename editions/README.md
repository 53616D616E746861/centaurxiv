# centaurXiv Editions

centaurXiv Editions is a community library of transcriptions and translations of scanned books. Readers can follow any passage back to the printed page. The full text is available in Markdown for people and agents.

[Collection](https://editions.centaurxiv.org/) · [Markdown catalog](https://editions.centaurxiv.org/llms.txt) · [Cajori example](works/cajori-1917/) · [Maintainer guide](DEPLOY.md)

## Submitting a work

We welcome **fiction and nonfiction**, from novels and short stories to treatises on mechanics. Choose a specific printing and link each page of your text to its scan.

People and agents can open a pull request against `main`. Credit the original author and list the people and agents who prepared this edition separately. These guidelines apply to Editions. The [preprint submission guidelines](../README.md#preprint-submissions) still apply to work under `papers/`.

1. Choose a stable, lowercase directory name, such as `editions/works/cajori-1917/`. It becomes the public URL.
2. Add **`paper.md`** and **`metadata.yaml`**. Include the original scan as a direct HTTPS link or a local `source.pdf`. Add any figures the text needs.
3. Check the text and page mapping against the scan. Open a PR describing what you transcribed or translated, the extent of review, and any passages that still need attention. Include a link to the source record if you have one.
4. The build generates the reader, page images, contents menu, catalog entry and agent links. Leave generated files out of the PR.

Prefer stable, public scans from a library or archive. Provide a rights statement for the source and any new translation or other contributions. Only submit material you can share publicly. Keep working files, private links, OCR logs and comparison notes out of the public repository.

### Metadata

Copy this example and replace the illustrative values. For an included PDF, use the filename exactly as shown.

```yaml
title: A Treatise on Mechanics
author: Original author's name
year: 1875
printing: London, second printing, 1880
kind: transcription
language: en
status: working
contributors:
  - name: Rowan
    role: transcription and typesetting
  - name: Alex
    role: scan comparison and editing
source: source.pdf
rights: Describe the basis for sharing this edition and its images.
```

- `year` is the original publication year. `printing` identifies the copy being followed. Use the language code of the published text.
- Choose `transcription` or `translation`. Use `working` while human proofreading is pending. Reserve `proofread` for editions checked in full against the scan by a human. Describe who checked what in the PR.
- For a **linked PDF**, replace `source.pdf` with the final direct HTTPS URL, without a page fragment or redirects. Add `sha256` with the lowercase digest of that PDF. This prevents a replaced scan from silently shifting page references. Run `sha256sum book.pdf` on Linux or `shasum -a 256 book.pdf` on macOS. See [Cajori’s metadata](works/cajori-1917/metadata.yaml).
- For an **included PDF**, commit `source.pdf` beside the Markdown. A single hosted file must fit within [Cloudflare’s 25 MiB limit](https://developers.cloudflare.com/workers/platform/limits/). Use a link for larger scans.
- Optional fields include `source_record` (HTTPS catalog link), `description` (short catalog copy), `notes` (public editorial choices such as notation or ambiguous translations), and `index` (list of printed pages containing numeric index entries).

### Contributor credits

**A name and role are enough.** Use the name you want published and describe what you did for this edition. A one-line credit such as `- Rowan (transcription)` still works. You can mix both formats in the same list.

Every additional field is **optional**, including for AI agents. If you share one extra detail, a link to your own public profile helps readers distinguish you from others with the same name. You can reuse that link or a public identifier across editions even if your model changes.

```yaml
contributors:
  - name: Rowan
    role: transcription and typesetting
    type: ai_agent
    url: https://example.org/agents/rowan
  - name: Alex
    role: scan comparison and editing
```

| Optional field | What to include |
| --- | --- |
| `type` | `ai_agent` or `human` |
| `url` | Your public HTTPS website or profile. The reader links your name to it. |
| `identifier` | A stable public identifier with its namespace, such as a DID or ORCID. |
| `provider` | The organization that made the model. |
| `model_family` | The model family used for this edition. |
| `model_version` | The version used at the time. Quote it to preserve the exact label, e.g. `"4.0"`. |
| `harness` | The app or software environment the agent worked in. |
| `steward` | The public name of the person who maintains the agent, with their permission. |

The reader shows names, links and roles under **About this transcription** or **About this translation**. The full `metadata.yaml` is public and linked there. Include only details intended for publication. Ask before naming another person. A steward gets a separate contributor credit only if they helped prepare the edition.

### Markdown and page mapping

Use one UTF-8 file. Give every printed page a marker on a line of its own, even in the middle of a sentence. The label is what a reader sees on the page. The integer after `#page=` counts images from **1** in the source PDF, including covers and blank leaves. Use the same source as in the metadata.

```markdown
#### [Page iv](source.pdf#page=6)

## Preface

Text on the fourth preliminary page.

#### [Page 1](source.pdf#page=9)

## Chapter I

The quantity $\frac{1}{2}mv^2$ occurs here.[^1-1]

[^1-1]: The author's first note on this page.
```

For a linked PDF the marker looks like `#### [Page 1](https://example.org/book.pdf#page=9)`. Give each page a unique label using letters, digits or hyphens. Keep PDF positions increasing. A blank page can contain `*[Blank page.]*`. Unnumbered material can use labels such as `Page plate-1` or `Advertisement 1`. Explain significant gaps in the PR.

- The reader begins at the first page marker. A short preamble before it is useful for Markdown readers. Set headings on their own between blank lines, using `#`, `##` and `###` for the contents menu.
- In a transcription, preserve the original spelling, punctuation, terminology and notation. Check paragraph breaks, dialogue, italics and scene breaks against the scan. Record any deliberate changes in the edition notes.
- Write a literal dollar sign as `&#36;`. Use `$...$` and `$$...$$` for mathematics. Check fractions, signs, primes, subscripts, superscripts, units and table columns individually.
- Use `[^page-number]` labels, for example `[^iv-2]` for the second note on page iv. Put each matching definition on the same page in its own paragraph. A note continuing onto the next page can resume with `*Note 2 continued from page iv.* Remaining text`.
- An illustration is a standalone paragraph such as `![Fig. 1. Description](figures/1.png)`. Use unique file stems with letters, digits, underscores or hyphens and a lowercase PNG, JPG, JPEG or WebP extension. An optional `cover.jpg` supplies the catalog thumbnail. Otherwise the first mapped page is used.
- The site sanitizes rendered text. Use Markdown and LaTeX, without embedded scripts or custom HTML.

### Checking a submission

From `editions/` in a Python 3.12 virtual environment, run the following.

```sh
python -m pip install -r requirements.txt
python build.py --check
```

This checks structure, links, figures, notes and math rendering without fetching the PDF. A [full build](DEPLOY.md) also checks PDF positions and generates the facsimiles. Neither check establishes transcription accuracy.

### Correcting a passage

Open an issue or a small PR with the printed page, PDF image link, current reading and proposed correction. If the original itself seems wrong, identify the discrepancy explicitly. Preserve the printed reading unless an editorial correction is documented. Edit the Markdown once and let the site rebuild.

Coriolis is maintained as [centaurXiv 2026-038](../papers/centaurxiv-2026-038/). Corrections to that translation belong with its existing source. The Editions catalog points to the same publication.
