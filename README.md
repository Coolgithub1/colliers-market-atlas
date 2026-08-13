# Colliers Market Atlas

Interactive market-intelligence dashboard for exploring a local collection of Colliers research reports by location, property type, and reporting period.

This is a separate project from the CBRE/Adam Natsheh Atlas. Publish it to its own GitHub repository and Pages URL.

## What it does

- Maps report activity as interactive market signals on a dark, vector-style world map.
- Filters by region, property type, month, saved views, and search term.
- Uses a quarter-based timeline; report volume controls the timeline-marker glow.
- Opens a signal dock with report tabs, extracted figures, source-page links, market pulse, a volume trend, and market comparison.
- Keeps the report dock visibly scrollable when a figure-rich report or comparison needs more room.

## Run locally

```powershell
npm ci
npm run dev
```

Open the local Vite URL shown in the terminal. To make a production build:

```powershell
npm run build
```

## Public app data

The deployed frontend reads these versioned static files:

| File | Purpose |
| --- | --- |
| `public/data/catalog.json` | Report metadata, filters, dates, and market coordinates. |
| `public/data/observations.json` | Extracted, source-cited market observations used in report previews. |

The app uses Vite's `BASE_URL`, so it works both locally and from the GitHub Pages project path.

## Refreshing the data locally

The raw PDF collection, local working data, logs, and API credentials are intentionally excluded from Git.

1. Set `COLLIERS_REPORTS_DIR` when your collection is not located at `C:\Users\Adonis\Desktop\collierreport\research_downloads`.
2. Rebuild the public catalog:

   ```powershell
   npm run catalog
   ```

The catalog generator uses the `ok` records in `manifest.csv`, exposes each report's public Colliers research page, and does not publish the downloaded PDFs.

## Privacy and data handling

- `.env` and every `.env.*` variant are ignored; API keys are never sent to the browser.
- The local Colliers PDFs, download manifest path, and any extraction cache are not committed or published.
- This initial build does not publish extracted figures. Reports show a clear pending state rather than fabricated metrics.
- Confirm your organization has authorization before sending a report to an external extraction model.

## Deployment

Pushing to `main` runs [`.github/workflows/deploy-pages.yml`](.github/workflows/deploy-pages.yml). The workflow builds the static Vite app with the correct repository base path and deploys the `dist/` artifact to GitHub Pages.
