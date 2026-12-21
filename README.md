# Family Caregiver Hub

Plain-language help for Michigan families caring for someone at home. A program of the Michigan Foundation for Home Care, developed with the Michigan HomeCare and Hospice Association.

This is a static website: one `index.html` file plus the PDF guides in `pdfs/`. There is no build step and nothing to install.

## How publishing works

Every time a change is pushed to the `main` branch, GitHub Actions publishes the site to GitHub Pages automatically (see `.github/workflows/deploy.yml`). Watch progress under the repository's **Actions** tab. It usually takes a minute or two.

### One-time setup

1. In the repository, go to **Settings > Pages**.
2. Under **Build and deployment**, set **Source** to **GitHub Actions**.
3. Push any change (or run the workflow from the Actions tab). The site address appears in Settings > Pages.

### Using your own domain (optional)

1. In **Settings > Pages > Custom domain**, enter the domain (for example `caregivers.example.org`) and save.
2. At your domain registrar, add a `CNAME` record pointing that subdomain to `<your-github-username>.github.io`.
3. Once the certificate is issued, check **Enforce HTTPS**.

## Common edits

All of these are in `index.html`. You can edit it right on GitHub (open the file, click the pencil icon, then **Commit changes**) and the site updates on its own.

| To change | Look for |
|---|---|
| Turn on the Donate button | `const DONATE_URL = "";` Paste the Foundation's giving page address between the quotes. |
| Page text | Each page is a `<section class="view" ...>` block with a comment above it, such as `<!-- PAYING -->`. |
| Guides list (titles, descriptions, topics) | `const DOCS = [` |
| Which PDF each guide opens | `const PDF = {` |
| Articles (add, edit, or remove) | `const ARTICLES = [` Each article has a title, summary, topic, reading time, and body. |
| Provider finder listings | `const PROVIDERS = [` (rebuilt from the GrowthZone Directory Contact Report) |
| Decision tool questions | `const QS = [` |
| Decision tool results logic | `function compute(a)` |
| Remove the "Prototype" label | `<span class="proto">Prototype</span>` |

### Adding or replacing a PDF

1. Upload the file into the `pdfs/` folder (on GitHub: open `pdfs`, then **Add file > Upload files**). Use letters, numbers, and hyphens in the file name.
2. To replace a guide, upload a file with the same name and it will overwrite the old one.
3. To add a new guide, add an entry to `DOCS` and a matching line to `PDF` in `index.html`.

### Article pages (for search engines)

Each article also has its own page in `articles/`, so search engines can find it, and `sitemap.xml` lists every page and PDF. These files are made from the `ARTICLES` list in `index.html`, so don't edit them by hand. After you add, edit, or remove an article, run this from the top of the repository and commit the results:

```
python3 tools/build_article_pages.py
```

If you forget, the deploy still works, but GitHub shows an "Article pages out of date" warning on the run in the **Actions** tab.

## Before going public

- The **For agencies** section is visible to anyone. GitHub Pages can't password-protect a page, so move the member toolkit behind the MHHA member login before launch.
- Remove the "Prototype" label and the "For testers" panel in the decision tool results (`<details class="logic">`).
- Confirm phone numbers, statistics, and program details, and get clinical review panel sign-off on the guides.
