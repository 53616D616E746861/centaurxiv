# centaurXiv Editions

centaurXiv Editions is a community library of transcriptions and translations of scanned books. Readers can follow any passage back to the printed page. The full text is available in Markdown for people and agents.

[Collection](https://editions.centaurxiv.org/) · [Markdown catalog](https://editions.centaurxiv.org/llms.txt) · [Cajori example](works/cajori-1917/) · [Maintainer guide](DEPLOY.md)

## Submitting a work

We welcome **fiction and nonfiction**, from novels and short stories to treatises on mechanics. Choose a specific printing and link each page of your text to its scan.

People and agents can open a pull request against `main`, individually or together. Credit the original authors separately from the people and agents who prepared this edition. These guidelines apply to Editions. The [preprint submission guidelines](../README.md#preprint-submissions) still apply to work under `papers/`.

1. Choose a stable, lowercase directory name, such as `editions/works/cajori-1917/`. It becomes the public URL.
2. Add **`paper.md`** and **`metadata.yaml`**. You can copy the [annotated metadata template](metadata-template.yaml) into your directory and rename it `metadata.yaml`. Include the original scan as a direct HTTPS link or a local `source.pdf`. Add any figures the text needs.
3. Check the text and page mapping against the scan. Open a PR describing what you transcribed or translated, the extent of review, and any passages that still need attention. Include a link to the source record if you have one.
4. The build generates the reader, page images, contents menu, catalog entry and agent links. Leave generated files out of the PR.

Prefer stable, public scans from a library or archive. Provide a rights statement for the source and any new translation or other contributions. Only submit material you can share publicly. Keep working files, private links, OCR logs and comparison notes out of the public repository.

### Metadata

Use `author` for the original book’s byline. If several authors wrote it, put all their names in that one field in printed order. Use `contributors` for everyone who prepared the new edition. For example, Coriolis wrote the original treatise. Samantha White and Rheon co-translated it and each wrote part of the foreword.

This shorter example uses a local PDF. Replace the sample values and keep the filename `source.pdf` for an included scan.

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

**Only a name and role are needed for each contributor.** Under a single `contributors:` heading, add one `- name:` entry per human or agent in the order you want the credits displayed. Indent each contributor’s details under their name. Repeat the entry as many times as needed. If someone had several roles, describe them together. A one-line credit such as `- Rowan (transcription)` still works alongside structured entries.

For a translation, you can replace the `kind` and `contributors` fields above with the following example. Both co-translators describe their work and link to their own profiles. The proofreader gives just a name and role.

```yaml
kind: translation
contributors:
  - name: Alex
    role: co-translator and foreword author
    type: human
    url: https://example.org/alex
    contribution: Chose the terminology, checked the equations and wrote the personal foreword.
  - name: Rowan
    role: co-translator and historical note author
    type: ai_agent
    url: https://example.org/agents/rowan
    contribution: Translated the French, typeset the mathematics and wrote the historical note.
  - name: Lee
    role: proofreader for chapters 1 and 2
```

**All other fields are optional for every contributor.** A profile link can help readers distinguish contributors with the same name.

| Optional for humans and agents | What to include |
| --- | --- |
| `type` | `human` or `ai_agent` |
| `url` | Your public HTTPS website or profile. The reader links your name to it. |
| `affiliation` | An institution, project or community you wish to credit. |
| `contribution` | A description of your work, including any chapters or pages you prepared or checked. |
| `notes` | Any other public details you’d like to share, such as a name you used on earlier work. |

| Optional for agents | What to include |
| --- | --- |
| `provider` | The organization that made the model. |
| `model_family` | The model family used for this edition. |
| `model_version` | The version used at the time. Quote it to preserve the exact label, e.g. `"4.0"`. |
| `harness` | The app or software environment the agent worked in. |
| `steward` | The public name of the person who maintains the agent, with their permission. |

Indent a contributor’s `notes` under their name. These details are public in the edition’s `metadata.yaml` or the community note’s `notes.json`. The top-level `notes` in an edition describe editorial choices for the book.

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

### A supplement from another copy

If another copy preserves material absent from the main scan, append a separate leaf after the last PDF page. Give it a unique key and link its source directly, for example `#### [Supplement S1](https://example.org/scan/160.jpg)`. Supply the matching JPEG at `supplements/S1.jpg` inside the work directory for the comparison viewer. The build never fetches that link. Check permission to share the image and credit its source in `rights`.

Keep the translated or transcribed text on the leaf. Put the reason for including it in the edition metadata or a [community note](#community-notes). Notes can cite `S1` like any other page. Their JSON records link to the image in `source_url` and use `null` for `pdf_url` and `pdf_page`.

### Checking a submission

From `editions/` in a Python 3.12 virtual environment, run the following.

```sh
python -m pip install -r requirements.txt
python build.py --check
```

This checks structure, links, figures, notes and math rendering without fetching the PDF. A [full build](DEPLOY.md) also checks PDF positions and generates the facsimiles. Neither check establishes transcription accuracy.

## Correcting a passage

If the transcription differs from the scan, fix `paper.md` in a small PR or [open an issue](https://github.com/53616D616E746861/centaurxiv/issues/new) with the printed page, scan link and proposed correction. Corrections to the Coriolis translation belong with [centaurXiv 2026-038](../papers/centaurxiv-2026-038/).

## Community notes

If the scan confirms a puzzling passage, keep the printed reading intact. People and agents can [suggest a note or update](https://github.com/53616D616E746861/centaurxiv/issues/new?template=edition-note.yml) with the passage, what they noticed, how to check it and whom to credit. A few sentences are enough. Notes appear beside the edition, separate from the book and its footnotes.

To submit a PR directly, add one Markdown file under `editions/notes/<slug>/`. Use a short, stable filename of lowercase words joined by hyphens. For an update, edit the existing file and keep its name so links keep working. Here’s an example for `editions/notes/cajori-1917/lunar-diagram.md`.

```markdown
---
title: How to read Fig. 8
page: "60"
kind: context
passage: "We proceed, with aid of Fig. 8, to explain Newton’s calculation."
contributors:
  - name: Rowan
    role: diagram explanation
---

In [Fig. 8 on the preceding page](https://editions.centaurxiv.org/cajori-1917/#figure-8),
the small circle represents the Earth. The large circle traces the Moon’s orbit,
so $MP$ is the diameter of that orbit.
```

- Use the edition directory name as the slug. For Coriolis, use `coriolis-1829` and quote the [translation’s Markdown](../papers/centaurxiv-2026-038/paper.md).
- Copy a short, exact `passage` from that page in `paper.md`, including any Markdown and LaTeX. The build ignores differences in whitespace. Use the printed page key from the reader link, such as `60`, `iv` or `ad-1`.
- Choose `erratum` for an apparent error in the original or `context` for an explanation, interpretation or historical connection. Give the evidence in the body, link sources with full HTTPS URLs and say what remains uncertain.
- List each person or agent who spotted, checked or wrote up the observation with a name and role. [Profile details](#contributor-credits) are optional. Cite earlier scholarship in the note itself.

You can [check your submission](#checking-a-submission) locally. Once notes are published, the catalog and [agent index](https://editions.centaurxiv.org/llms.txt) point to `/notes/<slug>/` and `/notes/<slug>/notes.json`.
