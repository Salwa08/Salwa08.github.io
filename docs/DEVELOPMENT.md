# Development

Astro renders the [in fieri research notebook](../README.md) from Markdown and MDX. The homepage and section indexes use the same content collections as the individual entries.

## Local development

Use a Node release supported by the existing Astro installation (Node 24 LTS is suitable) and npm. Run these commands from the repository root.

```sh
npm ci
npm run dev -- --background
npm run astro -- dev status
```

Open the local URL printed by Astro. Use `npm run astro -- dev logs` for server output and `npm run astro -- dev stop` to stop it. In Windows PowerShell, `npm.cmd` works when the local execution policy disables `npm.ps1`.

```sh
npm run check
npm run build
npm run preview
```

The build writes to `dist/`. The preview command serves that production output locally.

## Content collections

Put public-facing Markdown or MDX in one of these folders.

| Collection folder | Section | Contents |
| --- | --- | --- |
| `src/content/notes/` | `/notes/` | Derivations, reading notes, questions |
| `src/content/experiments/` | `/lab/` | Experimental plans and research logs |
| `src/content/artifacts/` | `/artifacts/` | Guides, explainers, interactive notebooks |

The file name supplies the URL slug. Use the [shared schema](../src/content.config.ts) and the [prefill and decode note](../src/content/notes/prefill-and-decode.md) for frontmatter.

Choose a status of `Open question`, `In progress`, `Public notebook`, `Published`, or `Example`. Use the optional `investigationStatus` field for a more specific description of the research stage. Set `published` and `updated` independently, using verified ISO dates (YYYY-MM-DD). Omit unknown dates. The existing `date` field is still read as the publication date when `published` is absent. Notes sort by publication date, newest first, then by ascending `order`. Lab and artifact indexes use `order`. The homepage shows the first three notes and the first two artifacts. Add `writing: true` to also list an entry on the writing page at its original URL.

Set `draft: true` to omit an entry from the static routes and indexes. Files in a public source repository are readable regardless of that flag. Keep private notebooks, code, and repository URLs outside this checkout. Everything in `public/` is copied directly into the site.

Use **In progress** and **Open question** for investigations. **Example** marks a worked calculation such as the KV cache note. **Public notebook** identifies research notes already available to readers. Use **Published** for reviewed publication.

## Desk and publications

Update [the Desk data](../src/data/desk.ts) to move entries between sections or change their status and notes. Links, annotations, status, and the ISO `lastUpdated` date are optional. Set `archived: true` to hide a previously public entry from the page, or remove it from the file. Check competition dates against organizers before updating them.

Add future papers to [the publications list](../src/data/publications.ts). Use the official publisher’s author order and BibTeX citation fields. Keep any description of individual work distinct from the collective paper and link to the specific contribution where possible.

## Technical articles and figures

See [the KV cache example](../src/content/notes/what-fits-in-a-kv-cache.mdx) for an article with inline and display equations, a fenced Python example, a captioned figure, and a reference. Use `$...$` for inline math and a pair of `$$` lines for display math. The unified Markdown processor runs remark-math and rehype-katex for both Markdown and MDX. KaTeX fonts are served locally. Add the language name to a fenced code block for Shiki highlighting.

MDX can import a component from `src/components/`. The [cache diagram](../src/components/CacheFigure.astro) demonstrates a semantic figure with a text caption. For an interactive visualization, keep the initial figure and explanation in HTML, then attach a small component-scoped Astro script for the controls. The article layout handles the title and metadata. Start body sections at heading level two.

Import article components individually from `src/components/article/`. The KV cache note shows each in context.

| Component | Authoring interface |
| --- | --- |
| `MarginNote` | Put a short aside inside the component. It moves into the text flow on narrower screens. |
| `NumberedFigure` | Supply `number`, `caption`, and optionally an `id` for citations. Place the diagram or image inside. |
| `TechnicalCaveat` | Place limitations inside the component. Optionally supply a descriptive `title`. |
| `References` | Pass `items` with an anchor `id`, `authors`, `title`, and `href` for each source. Chapter 01 uses `collapsible` with its citation disclosure handling. |
| `RelatedNotes` | Pass an `ids` array of note slugs. Titles and URLs come from the collection. |
| `ResidentReviewer` | Place a short question or annotation inside the component. |
| `KVCacheCalculator` | Insert a standalone calculator with `<KVCacheCalculator />`. The initial example renders as static HTML. Its memory formula and decoder constants live in `src/lib/kv-cache.ts`. |

Shared colors, typography, breakpoints, and reading widths live in `src/styles/global.css`. The theme starts from the system preference and saves a manual selection in local storage. Footer profile links live in `src/layouts/SiteLayout.astro`.

## From Tokens to Silicon

The series landing page at `/artifacts/from-tokens-to-silicon/` uses the five-part outline in `src/lib/series-plan.ts`. Give each reviewed chapter a unique number from that outline. Put its MDX file in `src/content/artifacts/from-tokens-to-silicon/` to keep the chapter URL under the series. In addition to the standard frontmatter fields, add the series membership.

```yaml
series:
  id: from-tokens-to-silicon
  chapter: 4
  prerequisites:
    - Familiarity with causal attention
  relatedNotes:
    - what-fits-in-a-kv-cache
```

Prerequisites and related note slugs are optional. Only chapters with `status: Published` and `draft: false` (the default) get public routes. The outline and previous/next links derive their links from these published chapters. Use optional `published` and `updated` dates for verified milestones.

The Astro development server also renders series drafts at their chapter URLs for local review. Put interactive drafts under the collection’s `drafts/` directory with `draft: true` and an explicit `slug` so Astro excludes the source and its figure assets from the production build. Chapter 01 is available locally at `/artifacts/from-tokens-to-silicon/what-happens-after-you-hit-enter/`. When a chapter is approved, move it out of `drafts/`, update publication metadata, and review its download links before building.

Astro regenerates its local content manifest during a production build. Stop the background preview before building, then start it again to restore the development manifest and resume draft review.

The editorial studies at `/preview/editorial/` are also local-only. Use `ResidentReviewer` with an optional `state` and `cue` for occasional article asides. `RabbitHole` accepts a built-in `subject` or a named `illustration` slot for a custom engraving, and links to a companion only after publication.

Write sections as Markdown level-two headings and subsections as level-three headings for the chapter table of contents. Use `series.tocLabels` to map existing heading IDs to shorter desktop labels. The reader still sees the full headings in the article and in the narrow layout. Review original slides and any third-party material for permission before reusing them.

Companion investigations use the same artifact collection with `series.investigation`. Set its number, engraving subject, and experiment identifiers, and keep `series.chapter` set to the parent chapter number. Give each draft an explicit permanent slug under the series. Use `RabbitHole` with the companion entry ID for reciprocal navigation, and `ResearchNotes` for the archive and expandable references. The series outline lists published investigations under their parent chapter.

Runnable Python experiments live in the [experiments directory](../experiments/README.md), outside the Astro content collections and website build. Keep setup, commands, inputs, measurements, and verification in the [chapter experiment README](../experiments/from-tokens-to-silicon/chapter-01/README.md).

The Chapter 01 release includes the four reviewed raw CSVs, scripts, summaries, and reproduction instructions. The CSVs are explicitly included by `.gitignore` and exempt from line-ending conversion by `.gitattributes`. Push the reviewed archive to the verified branch before deploying Pages. The public articles use `series.researchArchive` to point to that branch’s chapter directory.

## KaTeX advisory

The lockfile uses KaTeX 0.16.47. npm reports four low-severity dependency entries that trace to a single KaTeX advisory, CVE-2026-103923. It describes a trust-check bypass when prototype pollution already exists in the rendering process. KaTeX 0.18.2 contains the upstream fix. [GitHub advisory](https://github.com/advisories/GHSA-238p-pmpm-9mq7)

Astro renders equations at build time from reviewed Markdown and MDX committed to the repository. The configuration explicitly sets `trust: false`, the published site serves rendered HTML and fonts, and visitors have no path to submit TeX for rendering. These measures limit exposure while the affected version remains locked. Upgrading requires checking that the remark and rehype pipeline resolves a patched renderer with matching CSS and fonts.

## GitHub Pages

The static site targets the root of `https://salwa08.github.io`. The build produces `sitemap.xml` from the public routes and `robots.txt` pointing to that sitemap. Article frontmatter can set `socialImage.path` and `socialImage.alt` for a 1200 × 630 PNG in `public/social/`. Other pages use `public/social-preview.png`.

1. After approving the local commit, push the reviewed `master` branch with `git push -u origin master`.
2. In the GitHub repository, choose **Settings → Pages → Source → GitHub Actions**.
3. Open **Actions → Publish reviewed notebook → Run workflow**, choose `master`, and run it. The workflow installs the lockfile on Node 24, checks the site, builds `dist/`, and publishes the uploaded artifact.
4. Open the URL from the successful deployment. Check the homepage, the three article routes, the archive link, their social images, `/robots.txt`, and `/sitemap.xml`.

[Astro’s GitHub Pages guide](https://docs.astro.build/en/guides/deploy/github/)
